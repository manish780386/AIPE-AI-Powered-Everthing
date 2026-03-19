from celery import shared_task


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def process_resume_analysis(self, analysis_id: int):
    analysis = None
    try:
        from .models import ResumeAnalysis
        from .ai_service import analyze_resume

        analysis = ResumeAnalysis.objects.get(id=analysis_id)
        analysis.status = ResumeAnalysis.STATUS_PROCESSING
        analysis.save(update_fields=['status'])

        result = analyze_resume(analysis.raw_text, analysis.target_role)

        analysis.score            = result.get('score', 0)
        analysis.ats_score        = result.get('ats_score', 0)
        analysis.summary          = result.get('summary', '')
        analysis.strengths        = result.get('strengths', [])
        analysis.weaknesses       = result.get('weaknesses', [])
        analysis.suggestions      = result.get('suggestions', [])
        analysis.missing_keywords = result.get('missing_keywords', [])
        analysis.section_scores   = result.get('section_scores', {})
        analysis.status           = ResumeAnalysis.STATUS_DONE
        analysis.save()

        profile = getattr(analysis.user, 'profile', None)
        if profile:
            profile.resume_score = analysis.score
            profile.save(update_fields=['resume_score'])

        try:
            from apps.notifications.utils import push_notification
            push_notification(
                user=analysis.user, notif_type='resume_done',
                title='Resume Analysis Complete',
                message=f'Your resume scored {analysis.score}/100.',
                link=f'/resume/{analysis.id}/',
            )
        except Exception:
            pass

    except Exception as exc:
        if analysis:
            analysis.status = 'failed'
            analysis.save(update_fields=['status'])
        raise self.retry(exc=exc)