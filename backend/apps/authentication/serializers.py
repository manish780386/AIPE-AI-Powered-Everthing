from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.password_validation import validate_password
from .models import User, UserProfile


# ── Custom JWT payload ─────────────────────────────────────────────────────────
class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Add custom claims
        token['email']     = user.email
        token['full_name'] = user.full_name
        token['plan']      = user.plan
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = {
            'id':        self.user.id,
            'email':     self.user.email,
            'full_name': self.user.full_name,
            'plan':      self.user.plan,
            'avatar':    self.user.avatar.url if self.user.avatar else None,
        }
        return data


# ── Register ───────────────────────────────────────────────────────────────────
class RegisterSerializer(serializers.ModelSerializer):
    password  = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True, label='Confirm password')

    class Meta:
        model  = User
        fields = ['email', 'full_name', 'password', 'password2']

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password': 'Passwords do not match.'})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        UserProfile.objects.create(user=user)   # auto-create profile
        return user


# ── User ───────────────────────────────────────────────────────────────────────
class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model  = UserProfile
        fields = [
            'current_role', 'target_role', 'skills',
            'experience_yrs', 'linkedin_url', 'github_url',
            'resume_score', 'interviews_done', 'study_hours',
        ]


class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model  = User
        fields = [
            'id', 'email', 'full_name', 'avatar', 'bio',
            'plan', 'resume_limit', 'code_limit', 'interview_limit',
            'study_limit', 'is_verified', 'date_joined', 'profile',
        ]
        read_only_fields = ['id', 'email', 'plan', 'is_verified', 'date_joined']


# ── Change Password ────────────────────────────────────────────────────────────
class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True, validators=[validate_password])

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Old password is incorrect.')
        return value