from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from tasks.models import Task
from .models import Notification


@shared_task
def create_notification_task(
    recipient_id,
    notification_type,
    title,
    message,
    related_task_id=None
):
    notification = Notification.objects.create(
        recipient_id=recipient_id,
        notification_type=notification_type,
        title=title,
        message=message,
        related_task_id=related_task_id
    )

    return notification.id


@shared_task
def send_deadline_reminders():
    now = timezone.now()
    reminder_limit = now + timedelta(hours=24)

    upcoming_tasks = Task.objects.filter(
        due_date__gt=now,
        due_date__lte=reminder_limit,
        status__in=[
            Task.Status.TODO,
            Task.Status.IN_PROGRESS,
            Task.Status.REVIEW,
        ],
        assigned_to__isnull=False,
    ).select_related('assigned_to')

    created_count = 0

    for task in upcoming_tasks:
        already_notified = Notification.objects.filter(
            recipient=task.assigned_to,
            notification_type=Notification.Type.TASK_DUE_SOON,
            related_task=task,
            created_at__gte=now - timedelta(hours=24),
        ).exists()

        if already_notified:
            continue

        Notification.objects.create(
            recipient=task.assigned_to,
            notification_type=Notification.Type.TASK_DUE_SOON,
            title='Task deadline approaching',
            message=(
                f'Your task "{task.title}" is due soon.'
            ),
            related_task=task,
        )

        created_count += 1

    return created_count