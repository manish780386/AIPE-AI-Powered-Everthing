from rest_framework import serializers
from .models import InterviewSession, InterviewMessage


class InterviewMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model  = InterviewMessage
        fields = ['id', 'role', 'content', 'score', 'ai_feedback', 'created_at']


class InterviewSessionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = InterviewSession
        fields = ['title', 'role', 'company', 'interview_type', 'difficulty']


class InterviewSessionSerializer(serializers.ModelSerializer):
    messages = InterviewMessageSerializer(many=True, read_only=True)

    class Meta:
        model  = InterviewSession
        fields = [
            'id', 'title', 'role', 'company', 'interview_type', 'difficulty',
            'status', 'overall_score', 'feedback_summary', 'strengths',
            'improvements', 'messages', 'created_at', 'completed_at',
        ]


class InterviewSessionListSerializer(serializers.ModelSerializer):
    class Meta:
        model  = InterviewSession
        fields = ['id', 'title', 'role', 'interview_type', 'difficulty', 'status', 'overall_score', 'created_at']