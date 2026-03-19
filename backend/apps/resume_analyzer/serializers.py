from rest_framework import serializers
from .models import ResumeAnalysis


class ResumeUploadSerializer(serializers.Serializer):
    file        = serializers.FileField()
    target_role = serializers.CharField(max_length=100, required=False, allow_blank=True)

    def validate_file(self, value):
        if not value.name.lower().endswith('.pdf'):
            raise serializers.ValidationError('Only PDF files are supported.')
        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError('File size must be under 5 MB.')
        return value


class ResumeAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model  = ResumeAnalysis
        fields = [
            'id', 'file_name', 'status', 'score', 'ats_score',
            'summary', 'strengths', 'weaknesses', 'suggestions',
            'missing_keywords', 'section_scores', 'target_role',
            'created_at',
        ]
        read_only_fields = fields