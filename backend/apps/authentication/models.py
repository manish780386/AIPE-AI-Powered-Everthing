from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user  = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff',     True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active',    True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    PLAN_FREE    = 'free'
    PLAN_PRO     = 'pro'
    PLAN_ENTERPRISE = 'enterprise'
    PLAN_CHOICES = [
        (PLAN_FREE,       'Free'),
        (PLAN_PRO,        'Pro'),
        (PLAN_ENTERPRISE, 'Enterprise'),
    ]

    email        = models.EmailField(unique=True)
    full_name    = models.CharField(max_length=150, blank=True)
    avatar       = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio          = models.TextField(blank=True)
    plan         = models.CharField(max_length=20, choices=PLAN_CHOICES, default=PLAN_FREE)

    # Limits (updated by plan)
    resume_limit    = models.PositiveIntegerField(default=5)
    code_limit      = models.PositiveIntegerField(default=10)
    interview_limit = models.PositiveIntegerField(default=5)
    study_limit     = models.PositiveIntegerField(default=3)

    is_active    = models.BooleanField(default=True)
    is_staff     = models.BooleanField(default=False)
    is_verified  = models.BooleanField(default=False)

    date_joined  = models.DateTimeField(default=timezone.now)
    last_login   = models.DateTimeField(blank=True, null=True)

    objects = UserManager()

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['full_name']

    class Meta:
        db_table  = 'users'
        ordering  = ['-date_joined']
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.email

    @property
    def short_name(self):
        return self.full_name.split()[0] if self.full_name else self.email.split('@')[0]

    def upgrade_plan(self, plan: str):
        limits = {
            'pro':        {'resume_limit': 50,  'code_limit': 100, 'interview_limit': 50,  'study_limit': 30},
            'enterprise': {'resume_limit': 9999, 'code_limit': 9999, 'interview_limit': 9999, 'study_limit': 9999},
        }
        if plan in limits:
            for field, val in limits[plan].items():
                setattr(self, field, val)
            self.plan = plan
            self.save()


class UserProfile(models.Model):
    user           = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    current_role   = models.CharField(max_length=100, blank=True)
    target_role    = models.CharField(max_length=100, blank=True)
    skills         = models.JSONField(default=list)        # ['Python', 'Django', ...]
    experience_yrs = models.PositiveSmallIntegerField(default=0)
    linkedin_url   = models.URLField(blank=True)
    github_url     = models.URLField(blank=True)
    resume_score   = models.PositiveSmallIntegerField(default=0)
    interviews_done = models.PositiveIntegerField(default=0)
    study_hours    = models.FloatField(default=0.0)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_profiles'

    def __str__(self):
        return f'Profile — {self.user.email}'