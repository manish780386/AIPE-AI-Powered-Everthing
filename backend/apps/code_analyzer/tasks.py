from celery import shared_task


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def process_code_review(self, review_id: int):
    review = None
    try:
        from .models import CodeReview
        from .ai_service import analyze_code

        review = CodeReview.objects.get(id=review_id)
        review.status = CodeReview.STATUS_PROCESSING
        review.save(update_fields=['status'])

        result = analyze_code(review.code, review.language, review.context)

        review.quality_score   = result.get('quality_score', 0)
        review.summary         = result.get('summary', '')
        review.bugs            = result.get('bugs', [])
        review.security_issues = result.get('security_issues', [])
        review.optimizations   = result.get('optimizations', [])
        review.best_practices  = result.get('best_practices', [])
        review.refactored_code = result.get('refactored_code', '')
        review.status          = CodeReview.STATUS_DONE
        review.save()

        try:
            from apps.notifications.utils import push_notification
            push_notification(
                user=review.user, notif_type='code_done',
                title='Code Review Complete',
                message=f'"{review.title}" scored {review.quality_score}/100.',
                link=f'/code/{review.id}/',
            )
        except Exception:
            pass

    except Exception as exc:
        if review:
            review.status = 'failed'
            review.save(update_fields=['status'])
        raise self.retry(exc=exc)