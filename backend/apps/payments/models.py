from django.db import models
from django.conf import settings


class Plan(models.Model):
    name        = models.CharField(max_length=50, unique=True)   # free, pro, enterprise
    display_name= models.CharField(max_length=100)
    price_inr   = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    price_usd   = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    resume_limit    = models.PositiveIntegerField(default=5)
    code_limit      = models.PositiveIntegerField(default=10)
    interview_limit = models.PositiveIntegerField(default=5)
    study_limit     = models.PositiveIntegerField(default=3)
    features    = models.JSONField(default=list)   # list of feature strings
    is_active   = models.BooleanField(default=True)

    class Meta:
        db_table = 'plans'

    def __str__(self):
        return self.display_name


class Payment(models.Model):
    STATUS_CREATED  = 'created'
    STATUS_PAID     = 'paid'
    STATUS_FAILED   = 'failed'
    STATUS_REFUNDED = 'refunded'
    STATUS_CHOICES  = [
        (STATUS_CREATED,  'Created'),
        (STATUS_PAID,     'Paid'),
        (STATUS_FAILED,   'Failed'),
        (STATUS_REFUNDED, 'Refunded'),
    ]

    user             = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payments')
    plan             = models.ForeignKey(Plan, on_delete=models.SET_NULL, null=True)

    # Razorpay fields
    razorpay_order_id   = models.CharField(max_length=100, unique=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True)
    razorpay_signature  = models.CharField(max_length=255, blank=True)

    amount_inr  = models.DecimalField(max_digits=10, decimal_places=2)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_CREATED)

    created_at  = models.DateTimeField(auto_now_add=True)
    paid_at     = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.email} — ₹{self.amount_inr} — {self.status}'