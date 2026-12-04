
from django.test import TestCase
from rest_framework.exceptions import ValidationError

from users.models import User
from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project

from ai_assistant.tools.planner import (
    prepare_ai_action,
    prepare_ai_plan,
)


class AIPlannerTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='planner_user',
            email='planner@example.com',
            password='TestPassword123!'
        )

        self.workspace = Workspace.objects.create(
            name='Planner Workspace',
            owner=self.user,
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.user,
            role=WorkspaceMembership.Role.ADMIN,
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Existing Project',
            created_by=self.user,
        )

    def test_prepare_create_project_action(self):
        result = prepare_ai_action(
            user=self.user,
            action_data={
                'action_type': 'create_project',
                'workspace_id': self.workspace.id,
                'name': 'Website Redesign',
                'description': 'Redesign website',
            },
        )

        self.assertEqual(result['action_type'], 'create_project')
        self.assertEqual(result['name'], 'Website Redesign')

    def test_prepare_create_task_action(self):
        result = prepare_ai_action(
            user=self.user,
            action_data={
                'action_type': 'create_task',
                'project_id': self.project.id,
                'title': 'Build dashboard',
                'description': 'Create dashboard UI',
                'priority': 'HIGH',
            },
        )

        self.assertEqual(result['action_type'], 'create_task')
        self.assertEqual(result['title'], 'Build dashboard')
        self.assertEqual(result['priority'], 'HIGH')

    def test_unknown_action_is_rejected(self):
        with self.assertRaises(ValidationError):
            prepare_ai_action(
                user=self.user,
                action_data={
                    'action_type': 'delete_everything',
                },
            )

    def test_invalid_workspace_is_rejected(self):
        with self.assertRaises(ValidationError):
            prepare_ai_action(
                user=self.user,
                action_data={
                    'action_type': 'create_project',
                    'workspace_id': 999999,
                    'name': 'Unauthorized Project',
                },
            )

    def test_empty_plan_is_rejected(self):
        with self.assertRaises(ValidationError):
            prepare_ai_plan(
                user=self.user,
                title='Empty Plan',
                description='No actions',
                actions=[],
            )
