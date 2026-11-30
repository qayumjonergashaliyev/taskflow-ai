
from .models import Notification


def get_user_notifications(user):
    return Notification.objects.filter(
        recipient=user
    )


def get_unread_notifications(user):
    return get_user_notifications(user).filter(
        is_read=False
    )


def get_notification_by_id(*, user, notification_id):
    return get_user_notifications(user).filter(
        id=notification_id
    ).first()
