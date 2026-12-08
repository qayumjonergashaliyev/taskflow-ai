from unittest.mock import patch

from django.test import TestCase
from rest_framework.exceptions import NotFound

from users.models import User
from workspaces.models import Workspace
from projects.models import Project
from tasks.models import Task
from notifications.models import Notification
from notifications.services import (
    create_notification,
    mark_notification_as_read,
    mark_all_notifications_as_read,
    get_user_unread_queryset,
    delete_notification,
    notify_task_assigned,
)


class NotificationServicesTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner',
            email='owner@test.com',
            password='TestPass123!'
        )
        self.assignee = User.objects.create_user(
            username='assignee',
            email='assignee@test.com',
            password='TestPass123!'
        )
        self.other_user = User.objects.create_user(
            username='other',
            email='other@test.com',
            password='TestPass123!'
        )

        self.workspace = Workspace.objects.create(
            name='Test Workspace',
            owner=self.owner
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Test Project',
            created_by=self.owner
        )

        self.task = Task.objects.create(
            project=self.project,
            title='Test Task',
            created_by=self.owner,
            assigned_to=self.assignee
        )

        self.notification = Notification.objects.create(
            recipient=self.owner,
            notification_type=Notification.Type.TASK_ASSIGNED,
            title='Test notification',
            message='Test message'
        )

    # CREATE NOTIFICATION

    @patch('notifications.services.create_notification_task.delay')
    def test_create_notification_without_related_task(self, mock_delay):
        with self.captureOnCommitCallbacks(execute=True) as callbacks:
            create_notification(
                recipient=self.assignee,
                notification_type=Notification.Type.TASK_ASSIGNED,
                title='New task',
                message='A task was assigned.'
            )

        self.assertEqual(len(callbacks), 1)
        mock_delay.assert_called_once_with(
            recipient_id=self.assignee.id,
            notification_type=Notification.Type.TASK_ASSIGNED,
            title='New task',
            message='A task was assigned.',
            related_task_id=None
        )

    @patch('notifications.services.create_notification_task.delay')
    def test_create_notification_with_related_task(self, mock_delay):
        with self.captureOnCommitCallbacks(execute=True):
            create_notification(
                recipient=self.assignee,
                notification_type=Notification.Type.TASK_ASSIGNED,
                title='New task',
                message='A task was assigned.',
                related_task=self.task
            )

        mock_delay.assert_called_once_with(
            recipient_id=self.assignee.id,
            notification_type=Notification.Type.TASK_ASSIGNED,
            title='New task',
            message='A task was assigned.',
            related_task_id=self.task.id
        )

    # MARK AS READ

    def test_mark_notification_as_read(self):
        result = mark_notification_as_read(
            user=self.owner,
            notification_id=self.notification.id
        )

        self.notification.refresh_from_db()

        self.assertTrue(self.notification.is_read)
        self.assertEqual(result.id, self.notification.id)

    def test_mark_already_read_notification(self):
        self.notification.is_read = True
        self.notification.save()

        result = mark_notification_as_read(
            user=self.owner,
            notification_id=self.notification.id
        )

        self.assertTrue(result.is_read)

    def test_mark_notification_as_read_not_found(self):
        with self.assertRaises(NotFound):
            mark_notification_as_read(
                user=self.owner,
                notification_id=99999
            )

    # MARK ALL AS READ

    def test_mark_all_notifications_as_read(self):
        another_notification = Notification.objects.create(
            recipient=self.owner,
            notification_type=Notification.Type.COMMENT_ADDED,
            title='Another notification',
            message='Another message'
        )

        Notification.objects.create(
            recipient=self.other_user,
            notification_type=Notification.Type.COMMENT_ADDED,
            title='Private notification',
            message='Private message'
        )

        updated_count = mark_all_notifications_as_read(
            user=self.owner
        )

        self.assertEqual(updated_count, 2)

        self.notification.refresh_from_db()
        another_notification.refresh_from_db()

        self.assertTrue(self.notification.is_read)
        self.assertTrue(another_notification.is_read)

        self.assertEqual(
            get_user_unread_queryset(self.other_user).count(),
            1
        )

    def test_get_user_unread_queryset(self):
        Notification.objects.create(
            recipient=self.owner,
            notification_type=Notification.Type.COMMENT_ADDED,
            title='Read notification',
            message='Already read',
            is_read=True
        )

        queryset = get_user_unread_queryset(self.owner)

        self.assertEqual(queryset.count(), 1)
        self.assertEqual(queryset.first().id, self.notification.id)

    # DELETE NOTIFICATION

    def test_delete_notification(self):
        notification_id = self.notification.id

        delete_notification(
            user=self.owner,
            notification_id=notification_id
        )

        self.assertFalse(
            Notification.objects.filter(id=notification_id).exists()
        )

    def test_delete_notification_not_found(self):
        with self.assertRaises(NotFound):
            delete_notification(
                user=self.owner,
                notification_id=99999
            )

    # NOTIFY TASK ASSIGNED

    @patch('notifications.services.create_notification')
    def test_notify_task_assigned(self, mock_create):
        result = notify_task_assigned(
            task=self.task,
            assigned_by=self.owner
        )

        mock_create.assert_called_once_with(
            recipient=self.assignee,
            notification_type=Notification.Type.TASK_ASSIGNED,
            title='New task assigned',
            message='owner assigned you a new task: Test Task',
            related_task=self.task
        )

        self.assertEqual(result, mock_create.return_value)

    @patch('notifications.services.create_notification')
    def test_notify_task_without_assignee(self, mock_create):
        self.task.assigned_to = None
        self.task.save()

        result = notify_task_assigned(
            task=self.task,
            assigned_by=self.owner
        )

        self.assertIsNone(result)
        mock_create.assert_not_called()

    @patch('notifications.services.create_notification')
    def test_notify_task_assigned_by_same_user(self, mock_create):
        self.task.assigned_to = self.owner
        self.task.save()

        result = notify_task_assigned(
            task=self.task,
            assigned_by=self.owner
        )

        self.assertIsNone(result)
        mock_create.assert_not_called()
