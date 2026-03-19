from django.db import models
from django.conf import settings


class CodeReview(models.Model):
    STATUS_PENDING    = 'pending'
    STATUS_PROCESSING = 'processing'
    STATUS_DONE       = 'done'
    STATUS_FAILED     = 'failed'
    STATUS_CHOICES    = [
        (STATUS_PENDING,    'Pending'),
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_DONE,       'Done'),
        (STATUS_FAILED,     'Failed'),
    ]

    LANGUAGE_CHOICES = [
        ('python',     'Python'),
        ('javascript', 'JavaScript'),
        ('typescript', 'TypeScript'),
        ('java',       'Java'),
        ('cpp',        'C++'),
        ('c',          'C'),
        ('go',         'Go'),
        ('rust',       'Rust'),
        ('php',        'PHP'),
        ('ruby',       'Ruby'),
        ('swift',      'Swift'),
        ('kotlin',     'Kotlin'),
        ('other',      'Other'),
    ]

    user        = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='code_reviews')
    title       = models.CharField(max_length=200, blank=True, default='Untitled')
    code        = models.TextField()
    language    = models.CharField(max_length=20, choices=LANGUAGE_CHOICES, default='python')
    context     = models.TextField(blank=True, help_text='Optional: describe what the code is supposed to do')
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)

    # AI results
    quality_score  = models.PositiveSmallIntegerField(default=0)   # 0-100
    summary        = models.TextField(blank=True)
    bugs           = models.JSONField(default=list)    # [{line, severity, description, fix}]
    optimizations  = models.JSONField(default=list)
    security_issues= models.JSONField(default=list)
    best_practices = models.JSONField(default=list)
    refactored_code= models.TextField(blank=True)       # AI-rewritten version

    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'code_reviews'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.email} — {self.title} ({self.language})'

    @property
    def total_issues(self):
        return len(self.bugs) + len(self.security_issues)