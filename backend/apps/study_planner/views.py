from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import StudyPlan, StudyLog
from .serializers import (
    StudyPlanCreateSerializer, StudyPlanSerializer,
    StudyPlanListSerializer, StudyLogSerializer,
)


class StudyPlanCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        from .tasks import process_study_plan

        user = request.user
        if StudyPlan.objects.filter(user=user).count() >= user.study_limit:
            return Response({'error': f'Limit reached ({user.study_limit}). Upgrade.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = StudyPlanCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        plan = serializer.save(user=user)
        process_study_plan.delay(plan.id)

        return Response({'id': plan.id, 'status': plan.status, 'message': 'Study plan being generated.'}, status=status.HTTP_202_ACCEPTED)


class StudyPlanListView(generics.ListAPIView):
    serializer_class   = StudyPlanListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return StudyPlan.objects.filter(user=self.request.user)


class StudyPlanDetailView(generics.RetrieveAPIView):
    serializer_class   = StudyPlanSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return get_object_or_404(StudyPlan, id=self.kwargs['pk'], user=self.request.user)


class StudyPlanStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        plan = get_object_or_404(StudyPlan, id=pk, user=request.user)
        return Response({'id': plan.id, 'status': plan.status})


class StudyLogCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        plan = get_object_or_404(StudyPlan, id=pk, user=request.user)
        serializer = StudyLogSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        log, created = StudyLog.objects.update_or_create(
            plan=plan,
            week_number=serializer.validated_data['week_number'],
            day_number=serializer.validated_data['day_number'],
            defaults=serializer.validated_data,
        )

        if created and log.completed:
            plan.completed_days += 1
            plan.save(update_fields=['completed_days'])

        profile = getattr(request.user, 'profile', None)
        if profile and log.hours_spent:
            profile.study_hours += log.hours_spent
            profile.save(update_fields=['study_hours'])

        return Response(StudyLogSerializer(log).data)


class StudyPlanDeleteView(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return StudyPlan.objects.filter(user=self.request.user)