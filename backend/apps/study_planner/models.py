from django.db import models
from django.conf import settings


class StudyPlan(models.Model):
    STATUS_PENDING    = 'pending'
    STATUS_PROCESSING = 'processing'
    STATUS_ACTIVE     = 'active'
    STATUS_COMPLETED  = 'completed'
    STATUS_CHOICES    = [
        (STATUS_PENDING,    'Pending'),
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_ACTIVE,     'Active'),
        (STATUS_COMPLETED,  'Completed'),
    ]

    user            = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='study_plans')
    title           = models.CharField(max_length=200)
    goal            = models.TextField(help_text='What do you want to achieve?')
    current_level   = models.CharField(max_length=50, choices=[
        ('beginner','Beginner'), ('intermediate','Intermediate'), ('advanced','Advanced')
    ], default='beginner')
    duration_weeks  = models.PositiveSmallIntegerField(default=4)
    hours_per_day   = models.FloatField(default=2.0)
    topics          = models.JSONField(default=list)    # user-specified topics
    status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)

    # AI-generated plan
    overview        = models.TextField(blank=True)
    weekly_plan     = models.JSONField(default=list)    # [{week, theme, days: [{day, topics, hours, tasks}]}]
    resources       = models.JSONField(default=list)    # [{title, url, type}]
    milestones      = models.JSONField(default=list)    # [{week, milestone, check}]

    # Progress tracking
    completed_days  = models.PositiveIntegerField(default=0)
    total_days      = models.PositiveIntegerField(default=0)

    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'study_plans'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.email} — {self.title}'

    @property
    def progress_percent(self):
        if not self.total_days:
            return 0
        return round((self.completed_days / self.total_days) * 100)


class StudyLog(models.Model):
    """Daily study log entries — user checks off what they studied."""
    plan        = models.ForeignKey(StudyPlan, on_delete=models.CASCADE, related_name='logs')
    week_number = models.PositiveSmallIntegerField()
    day_number  = models.PositiveSmallIntegerField()
    notes       = models.TextField(blank=True)
    hours_spent = models.FloatField(default=0)
    completed   = models.BooleanField(default=False)
    logged_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'study_logs'
        unique_together = ('plan', 'week_number', 'day_number')