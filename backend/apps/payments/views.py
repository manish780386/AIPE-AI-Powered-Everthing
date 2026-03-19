import hmac
import hashlib
from django.conf import settings
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny

from .models import Plan, Payment


class PlanListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        plans = Plan.objects.filter(is_active=True).values(
            'name', 'display_name', 'price_inr', 'price_usd',
            'resume_limit', 'code_limit', 'interview_limit', 'study_limit', 'features'
        )
        return Response(list(plans))


class CreateOrderView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        plan_name = request.data.get('plan')
        try:
            plan = Plan.objects.get(name=plan_name, is_active=True)
        except Plan.DoesNotExist:
            return Response({'error': 'Invalid plan.'}, status=status.HTTP_400_BAD_REQUEST)

        if plan.price_inr == 0:
            return Response({'error': 'This is a free plan.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            import razorpay  # lazy import
            rzp = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
            rzp_order = rzp.order.create({
                'amount':   int(plan.price_inr * 100),
                'currency': 'INR',
                'payment_capture': 1,
            })
        except ImportError:
            return Response({'error': 'Payment gateway not configured.'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except Exception as e:
            return Response({'error': f'Payment error: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        payment = Payment.objects.create(
            user=request.user, plan=plan,
            razorpay_order_id=rzp_order['id'],
            amount_inr=plan.price_inr,
        )

        return Response({
            'order_id':   rzp_order['id'],
            'amount':     int(plan.price_inr * 100),
            'currency':   'INR',
            'key_id':     settings.RAZORPAY_KEY_ID,
            'payment_id': payment.id,
            'plan':       plan.display_name,
        })


class VerifyPaymentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        order_id   = request.data.get('razorpay_order_id')
        payment_id = request.data.get('razorpay_payment_id')
        signature  = request.data.get('razorpay_signature')

        try:
            payment = Payment.objects.get(razorpay_order_id=order_id, user=request.user)
        except Payment.DoesNotExist:
            return Response({'error': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)

        msg       = f'{order_id}|{payment_id}'.encode()
        secret    = settings.RAZORPAY_KEY_SECRET.encode()
        generated = hmac.new(secret, msg, hashlib.sha256).hexdigest()

        if not hmac.compare_digest(generated, signature):
            payment.status = Payment.STATUS_FAILED
            payment.save(update_fields=['status'])
            return Response({'error': 'Invalid signature.'}, status=status.HTTP_400_BAD_REQUEST)

        payment.razorpay_payment_id = payment_id
        payment.razorpay_signature  = signature
        payment.status              = Payment.STATUS_PAID
        payment.paid_at             = timezone.now()
        payment.save()

        request.user.upgrade_plan(payment.plan.name)

        try:
            from apps.notifications.utils import push_notification
            push_notification(
                user=request.user, notif_type='payment',
                title='Payment Successful!',
                message=f'You are now on {payment.plan.display_name} plan.',
                link='/dashboard/',
            )
        except Exception:
            pass

        return Response({
            'message': f'Payment verified! You are now on {payment.plan.display_name}.',
            'plan': request.user.plan
        })


class PaymentHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        payments = Payment.objects.filter(user=request.user).values(
            'id', 'razorpay_order_id', 'razorpay_payment_id',
            'amount_inr', 'status', 'created_at', 'paid_at',
            'plan__display_name',
        )
        return Response(list(payments))