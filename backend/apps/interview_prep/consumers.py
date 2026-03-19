"""
WebSocket consumer for real-time interview sessions.
Supports JWT token auth via query param: ?token=<access_token>
"""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone


class InterviewConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.session_id = self.scope['url_route']['kwargs']['session_id']
        self.user       = await self.get_authenticated_user()

        if not self.user:
            await self.close(code=4001)
            return

        await self.accept()

        # Send existing messages
        messages = await self.get_messages()
        await self.send(text_data=json.dumps({
            'type': 'history',
            'messages': messages,
        }))

    async def disconnect(self, close_code):
        pass  # Nothing to clean up with InMemory layer

    async def receive(self, text_data):
        try:
            data     = json.loads(text_data)
            msg_type = data.get('type')
            if msg_type == 'answer':
                await self.handle_answer(data.get('content', ''))
            elif msg_type == 'end_session':
                await self.handle_end_session()
        except Exception as e:
            await self.send(text_data=json.dumps({'type': 'error', 'message': str(e)}))

    async def handle_answer(self, user_answer: str):
        if not user_answer.strip():
            return

        await self.save_message('user', user_answer)
        await self.send(text_data=json.dumps({
            'type': 'message', 'role': 'user', 'content': user_answer,
        }))
        await self.send(text_data=json.dumps({'type': 'typing', 'is_typing': True}))

        try:
            session = await self.get_session()
            history = await self.get_history_for_ai()

            result = await database_sync_to_async(self._call_ai)(session, history, user_answer)

            ai_response = result.get('next_question', '')
            score       = result.get('score', 0)
            feedback    = result.get('feedback', '')
            is_complete = result.get('is_complete', False)

            await self.save_message('ai', ai_response, score=score, ai_feedback=feedback)
            await self.send(text_data=json.dumps({'type': 'typing', 'is_typing': False}))
            await self.send(text_data=json.dumps({
                'type': 'message', 'role': 'ai',
                'content': ai_response, 'score': score,
                'feedback': feedback, 'is_complete': is_complete,
            }))

            if is_complete:
                await self.handle_end_session()

        except Exception as e:
            await self.send(text_data=json.dumps({'type': 'typing', 'is_typing': False}))
            await self.send(text_data=json.dumps({'type': 'error', 'message': str(e)}))

    def _call_ai(self, session, history, user_answer):
        from apps.interview_prep.ai_service import evaluate_answer_and_followup
        return evaluate_answer_and_followup(
            role=session.role,
            interview_type=session.interview_type,
            difficulty=session.difficulty,
            conversation_history=history,
            user_answer=user_answer,
        )

    async def handle_end_session(self):
        try:
            session  = await self.get_session()
            messages = await self.get_history_for_ai()
            report   = await database_sync_to_async(self._call_feedback)(session, messages)
            await self.complete_session(report)
            await self.send(text_data=json.dumps({
                'type': 'session_complete', 'report': report,
            }))
        except Exception as e:
            await self.send(text_data=json.dumps({'type': 'error', 'message': str(e)}))

    def _call_feedback(self, session, messages):
        from apps.interview_prep.ai_service import generate_session_feedback
        return generate_session_feedback(role=session.role, messages=messages)

    # ── Auth via JWT query param ───────────────────────────────────────────────
    @database_sync_to_async
    def get_authenticated_user(self):
        try:
            from urllib.parse import parse_qs
            query_string = self.scope.get('query_string', b'').decode()
            params       = parse_qs(query_string)
            token_list   = params.get('token', [])

            if not token_list:
                # Try scope user (session auth)
                user = self.scope.get('user')
                return user if user and user.is_authenticated else None

            token_str = token_list[0]
            from rest_framework_simplejwt.tokens import AccessToken
            from apps.authentication.models import User
            token   = AccessToken(token_str)
            user_id = token['user_id']
            return User.objects.get(id=user_id)
        except Exception:
            return None

    # ── DB helpers ────────────────────────────────────────────────────────────
    @database_sync_to_async
    def get_session(self):
        from .models import InterviewSession
        return InterviewSession.objects.get(id=self.session_id, user=self.user)

    @database_sync_to_async
    def get_messages(self):
        from .models import InterviewMessage
        msgs = InterviewMessage.objects.filter(
            session_id=self.session_id
        ).order_by('created_at').values('id', 'role', 'content', 'score', 'ai_feedback', 'created_at')
        return [{**m, 'created_at': m['created_at'].isoformat()} for m in msgs]

    @database_sync_to_async
    def get_history_for_ai(self):
        from .models import InterviewMessage
        msgs     = InterviewMessage.objects.filter(session_id=self.session_id).order_by('created_at')
        role_map = {'ai': 'assistant', 'user': 'user'}
        return [{'role': role_map[m.role], 'content': m.content} for m in msgs]

    @database_sync_to_async
    def save_message(self, role, content, score=None, ai_feedback=''):
        from .models import InterviewMessage
        return InterviewMessage.objects.create(
            session_id=self.session_id, role=role,
            content=content, score=score, ai_feedback=ai_feedback,
        )

    @database_sync_to_async
    def complete_session(self, report):
        from .models import InterviewSession
        InterviewSession.objects.filter(id=self.session_id).update(
            status='completed',
            overall_score=report.get('overall_score', 0),
            feedback_summary=report.get('feedback_summary', ''),
            strengths=report.get('strengths', []),
            improvements=report.get('improvements', []),
            completed_at=timezone.now(),
        )