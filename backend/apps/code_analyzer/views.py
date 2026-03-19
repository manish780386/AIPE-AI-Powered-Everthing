from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import CodeReview
from .serializers import CodeReviewCreateSerializer, CodeReviewSerializer, CodeReviewListSerializer


class CodeReviewCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        from .tasks import process_code_review

        user = request.user
        if CodeReview.objects.filter(user=user).count() >= user.code_limit:
            return Response({'error': f'Limit reached ({user.code_limit}). Upgrade to Pro.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = CodeReviewCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save(user=user)
        process_code_review.delay(review.id)

        return Response({'id': review.id, 'status': review.status, 'message': 'Code submitted. AI reviewing.'}, status=status.HTTP_202_ACCEPTED)


class CodeReviewListView(generics.ListAPIView):
    serializer_class   = CodeReviewListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CodeReview.objects.filter(user=self.request.user)


class CodeReviewDetailView(generics.RetrieveAPIView):
    serializer_class   = CodeReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return get_object_or_404(CodeReview, id=self.kwargs['pk'], user=self.request.user)


class CodeReviewStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        r = get_object_or_404(CodeReview, id=pk, user=request.user)
        return Response({'id': r.id, 'status': r.status, 'quality_score': r.quality_score})


class CodeReviewDeleteView(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CodeReview.objects.filter(user=self.request.user)