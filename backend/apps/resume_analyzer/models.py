from django.db import models
from django.conf import settings


class ResumeAnalysis(models.Model):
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

    user        = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='resumes')
    file        = models.FileField(upload_to='resumes/%Y/%m/')
    file_name   = models.CharField(max_length=255)
    raw_text    = models.TextField(blank=True)   # extracted PDF text

    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    score       = models.PositiveSmallIntegerField(default=0)   # 0-100

    # AI-generated feedback (JSON)
    strengths        = models.JSONField(default=list)
    weaknesses       = models.JSONField(default=list)
    suggestions      = models.JSONField(default=list)
    missing_keywords = models.JSONField(default=list)
    ats_score        = models.PositiveSmallIntegerField(default=0)
    summary          = models.TextField(blank=True)

    # Section scores
    section_scores   = models.JSONField(default=dict)  # {'contact': 90, 'summary': 75, ...}

    target_role  = models.CharField(max_length=100, blank=True)
    pdf_report   = models.FileField(upload_to='reports/resume/', blank=True, null=True)

    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        db_table  = 'resume_analyses'
        ordering  = ['-created_at']
        verbose_name = 'Resume Analysis'

    def __str__(self):
        return f'{self.user.email} — {self.file_name} ({self.score})'