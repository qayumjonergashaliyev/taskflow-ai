
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.exceptions import PermissionDenied, ValidationError

from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project
from tasks.models import Task
from tasks.services import (
    is_workspace_member,
    validate_assignee,
    create_task,
    update_task,
    change_task_status,
    STATUS_TRANSITIONS,
)


User = get_user_model()


class TaskServiceTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='TestPassword123!',
        )
        self.member = User.objects.create_user(
            username='member',
            email='member@example.com',
            password='TestPassword123!',
        )
        self.outsider = User.objects.create_user(
            username='outsider',
            email='outsider@example.com',
            password='TestPassword123!',
        )

        self.workspace = Workspace.objects.create(
            name='Workspace',
            owner=self.owner,
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.owner,
            role=WorkspaceMembership.Role.ADMIN,
        )
        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.member,
            role=WorkspaceMembership.Role.MEMBER,
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Project',
            created_by=self.owner,
        )

        self.task = Task.objects.create(
            project=self.project,
            title='Existing task',
            created_by=self.owner,
        )

        self.other_workspace = Workspace.objects.create(
            name='Other workspace',
            owner=self.outsider,
        )
        self.other_project = Project.objects.create(
            workspace=self.other_workspace,
            name='Other project',
            created_by=self.outsider,
        )

    # is_workspace_member

    def test_workspace_owner_is_member(self):
        self.assertTrue(
            is_workspace_member(self.workspace, self.owner)
        )

    def test_workspace_member_is_member(self):
        self.assertTrue(
            is_workspace_member(self.workspace, self.member)
        )

    def test_outsider_is_not_member(self):
        self.assertFalse(
            is_workspace_member(self.workspace, self.outsider)
        )

    # validate_assignee

    def test_validate_assignee_none_is_allowed(self):
        result = validate_assignee(self.project, None)

        self.assertIsNone(result)

    def test_validate_assignee_workspace_member(self):
        result = validate_assignee(self.project, self.member)

        self.assertIsNone(result)

    def test_validate_assignee_outsider_raises_error(self):
        with self.assertRaises(ValidationError):
            validate_assignee(self.project, self.outsider)

    # create_task

    @patch('tasks.services.notify_task_assigned')
    def test_create_task_success(self, notify_mock):
        task = create_task(
            user=self.owner,
            validated_data={
                'project': self.project,
                'title': 'New task',
                'assigned_to': self.member,
                'priority': Task.Priority.HIGH,
            },
        )

        self.assertEqual(task.title, 'New task')
        self.assertEqual(task.created_by, self.owner)
        self.assertEqual(task.assigned_to, self.member)

        notify_mock.assert_called_once_with(
            task=task,
            assigned_by=self.owner,
        )

    @patch('tasks.services.notify_task_assigned')
    def test_create_task_without_assignee(self, notify_mock):
        task = create_task(
            user=self.owner,
            validated_data={
                'project': self.project,
                'title': 'Unassigned task',
            },
        )

        self.assertIsNone(task.assigned_to)
        notify_mock.assert_called_once_with(
            task=task,
            assigned_by=self.owner,
        )

    def test_create_task_non_member_raises_permission_denied(self):
        with self.assertRaises(PermissionDenied):
            create_task(
                user=self.outsider,
                validated_data={
                    'project': self.project,
                    'title': 'Forbidden task',
                },
            )

        self.assertFalse(
            Task.objects.filter(title='Forbidden task').exists()
        )

    def test_create_task_with_invalid_assignee(self):
        with self.assertRaises(ValidationError):
            create_task(
                user=self.owner,
                validated_data={
                    'project': self.project,
                    'title': 'Invalid assignee task',
                    'assigned_to': self.outsider,
                },
            )

        self.assertFalse(
            Task.objects.filter(
                title='Invalid assignee task'
            ).exists()
        )

    # update_task

    @patch('tasks.services.notify_task_assigned')
    def test_update_task_title(self, notify_mock):
        updated_task = update_task(
            task=self.task,
            user=self.owner,
            validated_data={'title': 'Updated title'},
        )

        self.assertEqual(updated_task.title, 'Updated title')
        notify_mock.assert_not_called()

    @patch('tasks.services.notify_task_assigned')
    def test_update_task_assignee_change_sends_notification(
        self, notify_mock
    ):
        updated_task = update_task(
            task=self.task,
            user=self.owner,
            validated_data={'assigned_to': self.member},
        )

        self.assertEqual(updated_task.assigned_to, self.member)
        notify_mock.assert_called_once_with(
            task=updated_task,
            assigned_by=self.owner,
        )

    @patch('tasks.services.notify_task_assigned')
    def test_update_task_same_assignee_does_not_notify(
        self, notify_mock
    ):
        self.task.assigned_to = self.member
        self.task.save(update_fields=['assigned_to'])

        update_task(
            task=self.task,
            user=self.owner,
            validated_data={'assigned_to': self.member},
        )

        notify_mock.assert_not_called()

    def test_update_task_with_non_member_user(self):
        with self.assertRaises(PermissionDenied):
            update_task(
                task=self.task,
                user=self.outsider,
                validated_data={'title': 'Forbidden update'},
            )

    def test_update_task_to_project_without_membership(self):
        with self.assertRaises(PermissionDenied):
            update_task(
                task=self.task,
                user=self.owner,
                validated_data={'project': self.other_project},
            )

    def test_update_task_with_invalid_assignee(self):
        with self.assertRaises(ValidationError):
            update_task(
                task=self.task,
                user=self.owner,
                validated_data={'assigned_to': self.outsider},
            )

    @patch('tasks.services.notify_task_assigned')
    def test_update_task_project_and_assignee(self, notify_mock):
        updated_task = update_task(
            task=self.task,
            user=self.owner,
            validated_data={
                'project': self.project,
                'assigned_to': self.member,
            },
        )

        self.assertEqual(updated_task.project, self.project)
        self.assertEqual(updated_task.assigned_to, self.member)
        notify_mock.assert_called_once()

    # change_task_status

    def test_change_status_to_invalid_value(self):
        with self.assertRaises(ValidationError):
            change_task_status(
                task=self.task,
                new_status='INVALID',
            )

    def test_change_status_to_same_status(self):
        original_updated_at = self.task.updated_at

        result = change_task_status(
            task=self.task,
            new_status=Task.Status.TODO,
        )

        self.assertEqual(result.status, Task.Status.TODO)
        self.assertEqual(result.updated_at, original_updated_at)

    def test_change_status_allowed_transition(self):
        result = change_task_status(
            task=self.task,
            new_status=Task.Status.IN_PROGRESS,
        )

        self.assertEqual(result.status, Task.Status.IN_PROGRESS)

    def test_change_status_disallowed_transition(self):
        with self.assertRaises(ValidationError):
            change_task_status(
                task=self.task,
                new_status=Task.Status.DONE,
            )

    def test_all_declared_status_transitions_are_valid(self):
        for current_status, allowed_statuses in STATUS_TRANSITIONS.items():
            for new_status in allowed_statuses:
                with self.subTest(
                    current=current_status,
                    new=new_status,
                ):
                    task = Task.objects.create(
                        project=self.project,
                        title=f'{current_status} to {new_status}',
                        created_by=self.owner,
                        status=current_status,
                    )

                    result = change_task_status(
                        task=task,
                        new_status=new_status,
                    )

                    self.assertEqual(result.status, new_status)
