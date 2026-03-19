from django.urls import path
from .views import PlanListView, CreateOrderView, VerifyPaymentView, PaymentHistoryView

urlpatterns = [
    path('plans/',          PlanListView.as_view(),      name='plan-list'),
    path('create-order/',   CreateOrderView.as_view(),   name='payment-create-order'),
    path('verify/',         VerifyPaymentView.as_view(),  name='payment-verify'),
    path('history/',        PaymentHistoryView.as_view(), name='payment-history'),
]