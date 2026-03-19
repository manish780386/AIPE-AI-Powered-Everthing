from django.urls import path
from .views import SessionCreateView, SessionListView, SessionDetailView, SessionDeleteView

urlpatterns = [
    path('session/',                  SessionCreateView.as_view(), name='interview-create'),
    path('sessions/',                 SessionListView.as_view(),   name='interview-list'),
    path('sessions/<int:pk>/',        SessionDetailView.as_view(), name='interview-detail'),
    path('sessions/<int:pk>/delete/', SessionDeleteView.as_view(), name='interview-delete'),
]