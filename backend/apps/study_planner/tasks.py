from celery import shared_task


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def process_study_plan(self, plan_id: int):
    try:
        from .models import StudyPlan
        from .ai_service import generate_study_plan

        plan = StudyPlan.objects.get(id=plan_id)
        plan.status = StudyPlan.STATUS_PROCESSING
        plan.save(update_fields=['status'])

        result = generate_study_plan(
            goal=plan.goal,
            current_level=plan.current_level,
            duration_weeks=plan.duration_weeks,
            hours_per_day=plan.hours_per_day,
            topics=plan.topics,
        )

        plan.overview    = result.get('overview', '')
        plan.weekly_plan = result.get('weekly_plan', [])
        plan.milestones  = result.get('milestones', [])
        plan.resources   = result.get('resources', [])
        plan.total_days  = plan.duration_weeks * 7
        plan.status      = StudyPlan.STATUS_ACTIVE
        plan.save()

    except Exception as exc:
        StudyPlan.objects.filter(id=plan_id).update(status='failed')
        raise self.retry(exc=exc)