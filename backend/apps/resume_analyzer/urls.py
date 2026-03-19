from django.urls import path
from .views import (
    ResumeUploadView, ResumeListView,
    ResumeDetailView, ResumeStatusView, ResumeDeleteView,
)

urlpatterns = [
    path('upload/',             ResumeUploadView.as_view(),  name='resume-upload'),
    path('',                    ResumeListView.as_view(),    name='resume-list'),
    path('<int:pk>/',           ResumeDetailView.as_view(),  name='resume-detail'),
    path('<int:pk>/status/',    ResumeStatusView.as_view(),  name='resume-status'),
    path('<int:pk>/delete/',    ResumeDeleteView.as_view(),  name='resume-delete'),
]