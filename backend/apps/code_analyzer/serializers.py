from rest_framework import serializers
from .models import CodeReview


class CodeReviewCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = CodeReview
        fields = ['title', 'code', 'language', 'context']

    def validate_code(self, value):
        if len(value.strip()) < 5:
            raise serializers.ValidationError('Code is too short.')
        if len(value) > 20000:
            raise serializers.ValidationError('Code must be under 20,000 characters.')
        return value


class CodeReviewSerializer(serializers.ModelSerializer):
    total_issues = serializers.ReadOnlyField()

    class Meta:
        model  = CodeReview
        fields = [
            'id', 'title', 'language', 'status', 'quality_score',
            'summary', 'bugs', 'security_issues', 'optimizations',
            'best_practices', 'refactored_code', 'total_issues', 'created_at',
        ]
        read_only_fields = fields


class CodeReviewListSerializer(serializers.ModelSerializer):
    total_issues = serializers.ReadOnlyField()

    class Meta:
        model  = CodeReview
        fields = ['id', 'title', 'language', 'status', 'quality_score', 'total_issues', 'created_at']