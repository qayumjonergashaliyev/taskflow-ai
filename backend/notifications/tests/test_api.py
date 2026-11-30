
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status

from users.models import User
from notifications.models import Notification


class NotificationAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='testuser@test.com',
            password='TestPass123!'
        )

        self.other_user = User.objects.create_user(
            username='otheruser',
            email='otheruser@test.com',
            password='TestPass123!'
        )

        self.notification = Notification.objects.create(
            recipient=self.user,
            notification_type=Notification.Type.TASK_ASSIGNED,
            title='New task assigned',
            message='You have been assigned a new task.'
        )

        self.client.force_authenticate(user=self.user)

    def test_user_can_list_notifications(self):
        response = self.client.get(
            reverse('notification-list')
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_user_can_list_unread_notifications(self):
        response = self.client.get(
            reverse('notification-unread')
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_user_can_mark_notification_as_read(self):
        response = self.client.patch(
            reverse(
                'notification-read',
                kwargs={'pk': self.notification.id}
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_user_can_mark_all_as_read(self):
        response = self.client.patch(
            reverse('notification-read-all')
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_user_can_delete_notification(self):
        response = self.client.delete(
            reverse(
                'notification-delete',
                kwargs={'pk': self.notification.id}
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Notification.objects.filter(
                id=self.notification.id
            ).exists()
        )

    def test_user_cannot_access_other_users_notification(self):
        response = self.client.patch(
            reverse(
                'notification-read',
                kwargs={'pk': Notification.objects.create(
                    recipient=self.other_user,
                    notification_type=Notification.Type.COMMENT_ADDED,
                    title='Private notification',
                    message='This belongs to another user.'
                ).id}
            )
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
