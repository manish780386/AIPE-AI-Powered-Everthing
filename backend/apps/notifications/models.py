from django.db import models
from django.conf import settings


class Notification(models.Model):
    TYPE_RESUME    = 'resume_done'
    TYPE_CODE      = 'code_done'
    TYPE_INTERVIEW = 'interview_done'
    TYPE_STUDY     = 'study_reminder'
    TYPE_SYSTEM    = 'system'
    TYPE_PAYMENT   = 'payment'
    TYPE_CHOICES   = [
        (TYPE_RESUME,    'Resume Analysis Done'),
        (TYPE_CODE,      'Code Review Done'),
        (TYPE_INTERVIEW, 'Interview Complete'),
        (TYPE_STUDY,     'Study Reminder'),
        (TYPE_SYSTEM,    'System'),
        (TYPE_PAYMENT,   'Payment'),
    ]

    user       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    type       = models.CharField(max_length=30, choices=TYPE_CHOICES)
    title      = models.CharField(max_length=200)
    message    = models.TextField()
    link       = models.CharField(max_length=300, blank=True)   # frontend route to navigate to
    is_read    = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']

    def __str__(self):
        return f'[{self.type}] {self.user.email} — {self.title}'