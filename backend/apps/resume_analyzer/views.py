from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404

from .models import ResumeAnalysis
from .serializers import ResumeAnalysisSerializer, ResumeUploadSerializer


class ResumeUploadView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes     = [MultiPartParser, FormParser]

    def post(self, request):
        from .tasks import process_resume_analysis
        from .ai_service import extract_text_from_pdf

        user = request.user
        count = ResumeAnalysis.objects.filter(user=user).count()
        if count >= user.resume_limit:
            return Response(
                {'error': f'Plan limit reached ({user.resume_limit}). Upgrade to Pro.'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = ResumeUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        file        = serializer.validated_data['file']
        target_role = serializer.validated_data.get('target_role', '')

        raw_text = extract_text_from_pdf(file)
        file.seek(0)

        analysis = ResumeAnalysis.objects.create(
            user=user, file=file, file_name=file.name,
            raw_text=raw_text, target_role=target_role,
            status=ResumeAnalysis.STATUS_PENDING,
        )

        process_resume_analysis.delay(analysis.id)

        return Response({
            'id': analysis.id, 'status': analysis.status,
            'message': 'Resume uploaded. AI analysis running.'
        }, status=status.HTTP_202_ACCEPTED)


class ResumeListView(generics.ListAPIView):
    serializer_class   = ResumeAnalysisSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ResumeAnalysis.objects.filter(user=self.request.user)


class ResumeDetailView(generics.RetrieveAPIView):
    serializer_class   = ResumeAnalysisSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return get_object_or_404(ResumeAnalysis, id=self.kwargs['pk'], user=self.request.user)


class ResumeStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        a = get_object_or_404(ResumeAnalysis, id=pk, user=request.user)
        return Response({'id': a.id, 'status': a.status, 'score': a.score})


class ResumeDeleteView(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ResumeAnalysis.objects.filter(user=self.request.user)