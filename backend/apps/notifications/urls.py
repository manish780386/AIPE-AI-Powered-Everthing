from django.urls import path
from .views import NotificationListView, MarkReadView, UnreadCountView, NotificationDeleteView

urlpatterns = [
    path('',                      NotificationListView.as_view(),  name='notification-list'),
    path('unread/',               UnreadCountView.as_view(),       name='notification-unread-count'),
    path('mark-read/',            MarkReadView.as_view(),          name='notification-mark-all-read'),
    path('<int:pk>/mark-read/',   MarkReadView.as_view(),          name='notification-mark-read'),
    path('<int:pk>/delete/',      NotificationDeleteView.as_view(),name='notification-delete'),
]