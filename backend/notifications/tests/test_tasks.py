from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project
from tasks.models import Task
from notifications.models import Notification
from notifications.tasks import send_deadline_reminders


User = get_user_model()


class DeadlineReminderTaskTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='test-password-123'
        )

        self.workspace = Workspace.objects.create(
            name='Test Workspace',
            owner=self.user
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.user,
            role=WorkspaceMembership.Role.ADMIN
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Test Project',
            created_by=self.user
        )

    def create_task(self, title, due_date, status=Task.Status.TODO):
        return Task.objects.create(
            project=self.project,
            title=title,
            created_by=self.user,
            assigned_to=self.user,
            due_date=due_date,
            status=status
        )

    def test_creates_reminder_for_upcoming_task(self):
        task = self.create_task(
            title='Upcoming task',
            due_date=timezone.now() + timedelta(hours=12)
        )

        created_count = send_deadline_reminders()

        self.assertEqual(created_count, 1)

        notification = Notification.objects.get(
            related_task=task,
            notification_type=Notification.Type.TASK_DUE_SOON
        )

        self.assertEqual(notification.recipient, self.user)
        self.assertEqual(
            notification.title,
            'Task deadline approaching'
        )

    def test_does_not_create_duplicate_reminder(self):
        task = self.create_task(
            title='Upcoming task',
            due_date=timezone.now() + timedelta(hours=12)
        )

        first_count = send_deadline_reminders()
        second_count = send_deadline_reminders()

        self.assertEqual(first_count, 1)
        self.assertEqual(second_count, 0)

        self.assertEqual(
            Notification.objects.filter(
                related_task=task,
                notification_type=Notification.Type.TASK_DUE_SOON
            ).count(),
            1
        )

    def test_does_not_notify_completed_task(self):
        self.create_task(
            title='Completed task',
            due_date=timezone.now() + timedelta(hours=12),
            status=Task.Status.DONE
        )

        created_count = send_deadline_reminders()

        self.assertEqual(created_count, 0)

        self.assertEqual(
            Notification.objects.filter(
                notification_type=Notification.Type.TASK_DUE_SOON
            ).count(),
            0
        )
