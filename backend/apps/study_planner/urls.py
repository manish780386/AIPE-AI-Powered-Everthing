from django.urls import path
from .views import (
    StudyPlanCreateView, StudyPlanListView, StudyPlanDetailView,
    StudyPlanStatusView, StudyLogCreateView, StudyPlanDeleteView,
)

urlpatterns = [
    path('plan/',                  StudyPlanCreateView.as_view(),  name='study-plan-create'),
    path('plans/',                 StudyPlanListView.as_view(),    name='study-plan-list'),
    path('plans/<int:pk>/',        StudyPlanDetailView.as_view(),  name='study-plan-detail'),
    path('plans/<int:pk>/status/', StudyPlanStatusView.as_view(),  name='study-plan-status'),
    path('plans/<int:pk>/log/',    StudyLogCreateView.as_view(),   name='study-log-create'),
    path('plans/<int:pk>/delete/', StudyPlanDeleteView.as_view(),  name='study-plan-delete'),
]