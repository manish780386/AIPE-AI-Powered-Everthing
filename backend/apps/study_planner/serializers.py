from rest_framework import serializers
from .models import StudyPlan, StudyLog


class StudyPlanCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = StudyPlan
        fields = ['title', 'goal', 'current_level', 'duration_weeks', 'hours_per_day', 'topics']

    def validate_duration_weeks(self, v):
        if not (1 <= v <= 52):
            raise serializers.ValidationError('Duration must be 1–52 weeks.')
        return v

    def validate_hours_per_day(self, v):
        if not (0.5 <= v <= 12):
            raise serializers.ValidationError('Hours must be 0.5–12.')
        return v


class StudyLogSerializer(serializers.ModelSerializer):
    class Meta:
        model  = StudyLog
        fields = ['id', 'week_number', 'day_number', 'notes', 'hours_spent', 'completed', 'logged_at']


class StudyPlanSerializer(serializers.ModelSerializer):
    progress_percent = serializers.ReadOnlyField()
    logs = StudyLogSerializer(many=True, read_only=True)

    class Meta:
        model  = StudyPlan
        fields = [
            'id', 'title', 'goal', 'current_level', 'duration_weeks',
            'hours_per_day', 'topics', 'status', 'overview', 'weekly_plan',
            'milestones', 'resources', 'completed_days', 'total_days',
            'progress_percent', 'logs', 'created_at',
        ]
        read_only_fields = fields


class StudyPlanListSerializer(serializers.ModelSerializer):
    progress_percent = serializers.ReadOnlyField()

    class Meta:
        model  = StudyPlan
        fields = ['id', 'title', 'goal', 'status', 'duration_weeks', 'progress_percent', 'created_at']