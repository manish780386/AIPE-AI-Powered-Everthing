from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import InterviewSession, InterviewMessage
from .serializers import (
    InterviewSessionCreateSerializer, InterviewSessionSerializer,
    InterviewSessionListSerializer,
)


class SessionCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        from .ai_service import generate_first_question

        user = request.user
        if InterviewSession.objects.filter(user=user).count() >= user.interview_limit:
            return Response({'error': f'Limit reached ({user.interview_limit}). Upgrade.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = InterviewSessionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        session = serializer.save(user=user)

        first_question = generate_first_question(
            role=session.role,
            interview_type=session.interview_type,
            difficulty=session.difficulty,
            company=session.company,
        )
        InterviewMessage.objects.create(
            session=session, role=InterviewMessage.ROLE_AI, content=first_question,
        )

        return Response({
            'id': session.id, 'title': session.title,
            'first_question': first_question,
            'ws_url': f'/ws/interview/{session.id}/',
        }, status=status.HTTP_201_CREATED)


class SessionListView(generics.ListAPIView):
    serializer_class   = InterviewSessionListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return InterviewSession.objects.filter(user=self.request.user)


class SessionDetailView(generics.RetrieveAPIView):
    serializer_class   = InterviewSessionSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return get_object_or_404(InterviewSession, id=self.kwargs['pk'], user=self.request.user)


class SessionDeleteView(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return InterviewSession.objects.filter(user=self.request.user)