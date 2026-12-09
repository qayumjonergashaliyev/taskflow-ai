from django.test import TestCase
from django.contrib.auth import get_user_model

from notifications.models import Notification

User = get_user_model()


class NotificationModelTests(TestCase):

    def test_notification_string_representation(self):
        user = User.objects.create_user(
            username='notification_user',
            email='notification_user@test.com',
            password='TestPass123!'
        )

        notification = Notification.objects.create(
            recipient=user,
            notification_type=Notification.Type.TASK_ASSIGNED,
            title='New task assigned',
            message='A task has been assigned to you.'
        )

        self.assertEqual(
            str(notification),
            f'New task assigned - {user}'
        )