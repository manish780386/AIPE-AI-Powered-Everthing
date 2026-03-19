"""
WebSocket consumer — pushes real-time notifications to the user's browser.
ws://localhost:8000/ws/notifications/
"""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async


class NotificationConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        user = self.scope.get('user')
        if not user or not user.is_authenticated:
            await self.close(code=4001)
            return

        self.user       = user
        self.group_name = f'notifications_{user.id}'

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

        # Send unread count on connect
        unread = await self.get_unread_count()
        await self.send(text_data=json.dumps({'type': 'unread_count', 'count': unread}))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        if data.get('type') == 'mark_read':
            notif_id = data.get('id')
            if notif_id:
                await self.mark_as_read(notif_id)

    # ── Push notification (called from send_notification helper) ────────────
    async def notification_message(self, event):
        await self.send(text_data=json.dumps({
            'type':    'notification',
            'id':      event['id'],
            'notif_type': event['notif_type'],
            'title':   event['title'],
            'message': event['message'],
            'link':    event.get('link', ''),
        }))

    # ── DB helpers ────────────────────────────────────────────────────────────
    @database_sync_to_async
    def get_unread_count(self):
        from .models import Notification
        return Notification.objects.filter(user=self.user, is_read=False).count()

    @database_sync_to_async
    def mark_as_read(self, notif_id):
        from .models import Notification
        Notification.objects.filter(id=notif_id, user=self.user).update(is_read=True)