from django.urls import path
from .views import (
    CodeReviewCreateView, CodeReviewListView,
    CodeReviewDetailView, CodeReviewStatusView, CodeReviewDeleteView,
)

urlpatterns = [
    path('review/',          CodeReviewCreateView.as_view(), name='code-review-create'),
    path('',                 CodeReviewListView.as_view(),   name='code-review-list'),
    path('<int:pk>/',        CodeReviewDetailView.as_view(), name='code-review-detail'),
    path('<int:pk>/status/', CodeReviewStatusView.as_view(), name='code-review-status'),
    path('<int:pk>/delete/', CodeReviewDeleteView.as_view(), name='code-review-delete'),
]