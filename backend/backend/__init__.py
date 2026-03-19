# Safe celery import — won't crash if celery not configured yet
try:
    from .celery import app as celery_app
    __all__ = ('celery_app',)
except Exception:
    pass