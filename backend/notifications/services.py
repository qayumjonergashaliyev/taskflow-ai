
from rest_framework.exceptions import NotFound

from .models import Notification
from .selectors import get_notification_by_id


def create_notification(
    *,
    recipient,
    notification_type,
    title,
    message,
    related_task=None
):
    return Notification.objects.create(
        recipient=recipient,
        notification_type=notification_type,
        title=title,
        message=message,
        related_task=related_task
    )


def mark_notification_as_read(*, user, notification_id):
    notification = get_notification_by_id(
        user=user,
        notification_id=notification_id
    )

    if notification is None:
        raise NotFound('Notification not found.')

    if not notification.is_read:
        notification.is_read = True
        notification.save(update_fields=['is_read'])

    return notification


def mark_all_notifications_as_read(*, user):
    return get_user_unread_queryset(user).update(is_read=True)


def get_user_unread_queryset(user):
    return Notification.objects.filter(
        recipient=user,
        is_read=False
    )


def delete_notification(*, user, notification_id):
    notification = get_notification_by_id(
        user=user,
        notification_id=notification_id
    )

    if notification is None:
        raise NotFound('Notification not found.')

    notification.delete()



def notify_task_assigned(*, task, assigned_by):
    if task.assigned_to is None:
        return None

    if task.assigned_to_id == assigned_by.id:
        return None

    return create_notification(
        recipient=task.assigned_to,
        notification_type=Notification.Type.TASK_ASSIGNED,
        title='New task assigned',
        message=(
            f'{assigned_by.username} assigned you '
            f'a new task: {task.title}'
        ),
        related_task=task
    )
