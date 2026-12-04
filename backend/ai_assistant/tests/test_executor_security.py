
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.exceptions import ValidationError
from rest_framework.exceptions import NotFound

from ai_assistant.tools.executor import execute_action
from projects.models import Project
from tasks.models import Task
from workspaces.models import Workspace, WorkspaceMembership

User = get_user_model()


class AIExecutorSecurityTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username='security_owner',
            email='security_owner@example.com',
            password='TestPassword123!',
        )

        self.other_user = User.objects.create_user(
            username='security_other',
            email='security_other@example.com',
            password='TestPassword123!',
        )

        self.workspace = Workspace.objects.create(
            name='Owner Workspace',
            owner=self.owner,
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.owner,
            role='ADMIN',
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Owner Project',
            created_by=self.owner,
        )

        self.other_workspace = Workspace.objects.create(
            name='Other Workspace',
            owner=self.other_user,
        )

        WorkspaceMembership.objects.create(
            workspace=self.other_workspace,
            user=self.other_user,
            role='ADMIN',
        )

        self.other_project = Project.objects.create(
            workspace=self.other_workspace,
            name='Other Project',
            created_by=self.other_user,
        )

    def test_cannot_create_project_in_foreign_workspace(self):
        action = {
            'action_type': 'create_project',
            'workspace_id': self.other_workspace.id,
            'name': 'Unauthorized Project',
        }

        with self.assertRaises(NotFound):
            execute_action(
                user=self.owner,
                action=action,
            )

        self.assertFalse(
            Project.objects.filter(
                name='Unauthorized Project'
            ).exists()
        )


    def test_cannot_create_task_in_foreign_project(self):
        action = {
            'action_type': 'create_task',
            'project_id': self.other_project.id,
            'title': 'Unauthorized Task',
        }

        with self.assertRaises(ValidationError):
            execute_action(
                user=self.owner,
                action=action,
            )

        self.assertFalse(
            Task.objects.filter(
                title='Unauthorized Task'
            ).exists()
        )

    def test_unknown_action_is_rejected(self):
        action = {
            'action_type': 'delete_all_data',
        }

        with self.assertRaises(ValidationError):
            execute_action(
                user=self.owner,
                action=action,
            )

    def test_invalid_project_id_is_rejected(self):
        action = {
            'action_type': 'create_task',
            'project_id': -1,
            'title': 'Invalid Task',
        }

        with self.assertRaises(ValidationError):
            execute_action(
                user=self.owner,
                action=action,
            )

    def test_invalid_priority_is_rejected(self):
        action = {
            'action_type': 'create_task',
            'project_id': self.project.id,
            'title': 'Invalid Priority Task',
            'priority': 'SUPER_HIGH',
        }

        with self.assertRaises(ValidationError):
            execute_action(
                user=self.owner,
                action=action,
            )

    def test_unknown_action_fields_are_rejected(self):
        action = {
            'action_type': 'create_task',
            'project_id': self.project.id,
            'title': 'Test Task',
            'is_admin': True,
        }

        with self.assertRaises(ValidationError):
            execute_action(
                user=self.owner,
                action=action,
            )
