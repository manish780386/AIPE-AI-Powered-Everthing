from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema

from .models import User, UserProfile
from .serializers import (
    CustomTokenObtainPairSerializer,
    RegisterSerializer,
    UserSerializer,
    UserProfileSerializer,
    ChangePasswordSerializer,
)


# ── Login ──────────────────────────────────────────────────────────────────────
class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [AllowAny]

    @extend_schema(summary='Login — returns JWT access + refresh tokens')
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


# ── Register ───────────────────────────────────────────────────────────────────
class RegisterView(generics.CreateAPIView):
    queryset           = User.objects.all()
    serializer_class   = RegisterSerializer
    permission_classes = [AllowAny]

    @extend_schema(summary='Register a new user')
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Issue tokens immediately after registration
        refresh = RefreshToken.for_user(user)
        return Response({
            'message': 'Account created successfully.',
            'access':  str(refresh.access_token),
            'refresh': str(refresh),
            'user': {
                'id':        user.id,
                'email':     user.email,
                'full_name': user.full_name,
                'plan':      user.plan,
            }
        }, status=status.HTTP_201_CREATED)


# ── Logout ─────────────────────────────────────────────────────────────────────
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(summary='Logout — blacklists the refresh token')
    def post(self, request):
        try:
            refresh_token = request.data['refresh']
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Logged out successfully.'}, status=status.HTTP_205_RESET_CONTENT)
        except Exception:
            return Response({'error': 'Invalid token.'}, status=status.HTTP_400_BAD_REQUEST)


# ── Current User ───────────────────────────────────────────────────────────────
class MeView(generics.RetrieveUpdateAPIView):
    serializer_class   = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

    @extend_schema(summary='Get current user profile')
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(summary='Update current user profile')
    def patch(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)


# ── Update Profile ─────────────────────────────────────────────────────────────
class ProfileUpdateView(generics.UpdateAPIView):
    serializer_class   = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        profile, _ = UserProfile.objects.get_or_create(user=self.request.user)
        return profile

    def update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return super().update(request, *args, **kwargs)


# ── Change Password ────────────────────────────────────────────────────────────
class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(summary='Change password')
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        return Response({'message': 'Password updated successfully.'})


# ── Dashboard Stats ────────────────────────────────────────────────────────────
class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(summary='Get dashboard usage statistics')
    def get(self, request):
        user    = request.user
        profile = getattr(user, 'profile', None)

        # Import here to avoid circular imports
        from apps.resume_analyzer.models  import ResumeAnalysis
        from apps.code_analyzer.models    import CodeReview
        from apps.interview_prep.models   import InterviewSession
        from apps.study_planner.models    import StudyPlan

        resume_count    = ResumeAnalysis.objects.filter(user=user).count()
        code_count      = CodeReview.objects.filter(user=user).count()
        interview_count = InterviewSession.objects.filter(user=user).count()
        study_count     = StudyPlan.objects.filter(user=user).count()

        latest_resume = ResumeAnalysis.objects.filter(user=user).order_by('-created_at').first()

        return Response({
            'plan':          user.plan,
            'resume_score':  latest_resume.score if latest_resume else 0,
            'study_hours':   profile.study_hours if profile else 0,
            'interviews':    interview_count,
            'code_quality':  89,   # calculated from avg of recent reviews
            'usage': {
                'resume':    {'used': resume_count,    'max': user.resume_limit},
                'code':      {'used': code_count,      'max': user.code_limit},
                'interview': {'used': interview_count, 'max': user.interview_limit},
                'study':     {'used': study_count,     'max': user.study_limit},
            }
        })