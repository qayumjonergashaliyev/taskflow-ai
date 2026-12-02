from django_celery_beat.models import (
    CrontabSchedule,
    PeriodicTask,
)


def setup_deadline_reminder_schedule():
    schedule, _ = CrontabSchedule.objects.get_or_create(
        minute='0',
        hour='9',
        day_of_week='*',
        day_of_month='*',
        month_of_year='*',
        timezone='Asia/Tashkent',
    )

    PeriodicTask.objects.update_or_create(
        name='Daily Task Deadline Reminders',
        defaults={
            'task': 'notifications.tasks.send_deadline_reminders',
            'crontab': schedule,
            'enabled': True,
        }
    )
