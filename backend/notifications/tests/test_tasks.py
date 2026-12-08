
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from users.models import User
from workspaces.models import Workspace
from projects.models import Project
from tasks.models import Task
from notifications.models import Notification
from notifications.tasks import (
    create_notification_task,
    send_deadline_reminders,
)


class NotificationTaskTests(TestCase):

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

        self.workspace = Workspace.objects.create(
            name='Test Workspace',
            owner=self.owner
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Test Project',
            created_by=self.owner
        )

    def create_task(self, **kwargs):
        defaults = {
            'project': self.project,
            'title': 'Test Task',
            'created_by': self.owner,
            'assigned_to': self.assignee,
            'due_date': timezone.now() + timedelta(hours=12),
            'status': Task.Status.TODO,
        }
        defaults.update(kwargs)
        return Task.objects.create(**defaults)

    # CREATE NOTIFICATION TASK

    def test_create_notification_task_without_related_task(self):
        notification_id = create_notification_task.run(
            recipient_id=self.assignee.id,
            notification_type=Notification.Type.TASK_ASSIGNED,
            title='New task assigned',
            message='You have a new task.'
        )

        notification = Notification.objects.get(id=notification_id)

        self.assertEqual(notification.recipient, self.assignee)
        self.assertEqual(
            notification.notification_type,
            Notification.Type.TASK_ASSIGNED
        )
        self.assertEqual(notification.title, 'New task assigned')
        self.assertEqual(notification.message, 'You have a new task.')
        self.assertIsNone(notification.related_task)

    def test_create_notification_task_with_related_task(self):
        task = self.create_task()

        notification_id = create_notification_task.run(
            recipient_id=self.assignee.id,
            notification_type=Notification.Type.TASK_ASSIGNED,
            title='New task assigned',
            message='A task was assigned to you.',
            related_task_id=task.id
        )

        notification = Notification.objects.get(id=notification_id)

        self.assertEqual(notification.related_task, task)
        self.assertEqual(notification.recipient, self.assignee)

    # SEND DEADLINE REMINDERS

    def test_send_deadline_reminders(self):
        now = timezone.now()

        # Eslatma yaratilishi kerak
        upcoming_task = self.create_task(
            title='Upcoming task',
            due_date=now + timedelta(hours=12),
            status=Task.Status.TODO
        )

        # Oldindan eslatma yuborilgan — qayta yuborilmasligi kerak
        already_notified_task = self.create_task(
            title='Already notified task',
            due_date=now + timedelta(hours=10)
        )

        Notification.objects.create(
            recipient=self.assignee,
            notification_type=Notification.Type.TASK_DUE_SOON,
            title='Task deadline approaching',
            message='Previous reminder',
            related_task=already_notified_task
        )

        # Muddati 24 soatdan keyin — eslatma yaratilmasligi kerak
        self.create_task(
            title='Distant task',
            due_date=now + timedelta(hours=30)
        )

        # Muddati o'tgan — eslatma yaratilmasligi kerak
        self.create_task(
            title='Past task',
            due_date=now - timedelta(hours=1)
        )

        # Bajarilgan vazifa — eslatma yaratilmasligi kerak
        self.create_task(
            title='Completed task',
            due_date=now + timedelta(hours=5),
            status=Task.Status.DONE
        )

        # Mas'ul foydalanuvchisi yo'q — eslatma yaratilmasligi kerak
        self.create_task(
            title='Unassigned task',
            due_date=now + timedelta(hours=5),
            assigned_to=None
        )

        created_count = send_deadline_reminders.run()

        self.assertEqual(created_count, 1)

        reminder = Notification.objects.get(
            recipient=self.assignee,
            notification_type=Notification.Type.TASK_DUE_SOON,
            related_task=upcoming_task
        )

        self.assertEqual(
            reminder.title,
            'Task deadline approaching'
        )
        self.assertEqual(
            reminder.message,
            'Your task "Upcoming task" is due soon.'
        )

        self.assertEqual(
            Notification.objects.filter(
                notification_type=Notification.Type.TASK_DUE_SOON
            ).count(),
            2
        )

    def test_send_deadline_reminders_with_no_upcoming_tasks(self):
        self.create_task(
            title='Distant task',
            due_date=timezone.now() + timedelta(days=3)
        )

        created_count = send_deadline_reminders.run()

        self.assertEqual(created_count, 0)

        self.assertFalse(
            Notification.objects.filter(
                notification_type=Notification.Type.TASK_DUE_SOON
            ).exists()
        )
