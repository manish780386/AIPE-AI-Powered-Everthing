from django.db import models
from django.conf import settings


class InterviewSession(models.Model):
    TYPE_TECHNICAL   = 'technical'
    TYPE_BEHAVIORAL  = 'behavioral'
    TYPE_HR          = 'hr'
    TYPE_SYSTEM      = 'system_design'
    TYPE_CHOICES = [
        (TYPE_TECHNICAL,  'Technical'),
        (TYPE_BEHAVIORAL, 'Behavioral'),
        (TYPE_HR,         'HR'),
        (TYPE_SYSTEM,     'System Design'),
    ]

    STATUS_ACTIVE    = 'active'
    STATUS_COMPLETED = 'completed'
    STATUS_CHOICES   = [
        (STATUS_ACTIVE,    'Active'),
        (STATUS_COMPLETED, 'Completed'),
    ]

    user            = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='interview_sessions')
    title           = models.CharField(max_length=200)
    role            = models.CharField(max_length=100)          # e.g. "Senior Backend Engineer"
    company         = models.CharField(max_length=100, blank=True)
    interview_type  = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_TECHNICAL)
    difficulty      = models.CharField(max_length=10, choices=[('easy','Easy'),('medium','Medium'),('hard','Hard')], default='medium')
    status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)

    # Results (filled when session is completed)
    overall_score   = models.PositiveSmallIntegerField(default=0)
    feedback_summary= models.TextField(blank=True)
    strengths       = models.JSONField(default=list)
    improvements    = models.JSONField(default=list)

    created_at      = models.DateTimeField(auto_now_add=True)
    completed_at    = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'interview_sessions'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.email} — {self.title}'


class InterviewMessage(models.Model):
    ROLE_AI   = 'ai'
    ROLE_USER = 'user'
    ROLE_CHOICES = [
        (ROLE_AI,   'AI'),
        (ROLE_USER, 'User'),
    ]

    session     = models.ForeignKey(InterviewSession, on_delete=models.CASCADE, related_name='messages')
    role        = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content     = models.TextField()
    score       = models.PositiveSmallIntegerField(null=True, blank=True)   # for user answers
    ai_feedback = models.TextField(blank=True)                              # AI feedback per answer
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'interview_messages'
        ordering = ['created_at']

    def __str__(self):
        return f'[{self.role.upper()}] {self.session.title} — {self.content[:50]}'