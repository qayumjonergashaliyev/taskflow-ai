from django.contrib.auth import get_user_model
from django.test import TestCase

from rest_framework.exceptions import ValidationError

from ai_assistant.models import AIConversation, AIPlan
from ai_assistant.services import execute_ai_plan
from projects.models import Project
from workspaces.models import Workspace, WorkspaceMembership


User = get_user_model()


class AIPlanExecutionTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='test-password-123',
        )

        self.other_user = User.objects.create_user(
            username='other',
            email='other@example.com',
            password='test-password-123',
        )

        self.workspace = Workspace.objects.create(
            name='Test Workspace',
            owner=self.owner,
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.owner,
            role='ADMIN',
        )

        self.conversation = AIConversation.objects.create(
            user=self.owner,
            title='Project planning',
        )

        self.plan = AIPlan.objects.create(
            conversation=self.conversation,
            created_by=self.owner,
            title='Create website project',
            actions=[
                {
                    'action_type': 'create_project',
                    'workspace_id': self.workspace.id,
                    'name': 'Website Redesign',
                    'description': 'Redesign the website',
                }
            ],
        )

    def test_pending_plan_cannot_be_executed(self):
        with self.assertRaises(ValidationError):
            execute_ai_plan(
                user=self.owner,
                plan_id=self.plan.id,
            )

        self.assertEqual(Project.objects.count(), 0)

    def test_other_user_cannot_execute_plan(self):
        from rest_framework.exceptions import PermissionDenied

        self.plan.status = AIPlan.Status.APPROVED
        self.plan.save(update_fields=['status'])

        with self.assertRaises(PermissionDenied):
            execute_ai_plan(
                user=self.other_user,
                plan_id=self.plan.id,
            )

        self.assertEqual(Project.objects.count(), 0)

    def test_approved_plan_executes_successfully(self):
        self.plan.status = AIPlan.Status.APPROVED
        self.plan.save(update_fields=['status'])

        result = execute_ai_plan(
            user=self.owner,
            plan_id=self.plan.id,
        )

        self.assertEqual(result.status, AIPlan.Status.EXECUTED)
        self.assertTrue(
            Project.objects.filter(
                workspace=self.workspace,
                name='Website Redesign',
                created_by=self.owner,
            ).exists()
        )

    def test_invalid_action_rolls_back_transaction(self):
        self.plan.status = AIPlan.Status.APPROVED
        self.plan.actions = [
            {
                'action_type': 'create_project',
                'workspace_id': self.workspace.id,
                'name': 'First Project',
                'description': '',
            },
            {
                'action_type': 'unsupported_action',
            },
        ]
        self.plan.save()

        with self.assertRaises(ValidationError):
            execute_ai_plan(
                user=self.owner,
                plan_id=self.plan.id,
            )

        self.assertEqual(Project.objects.count(), 0)

        self.plan.refresh_from_db()
        self.assertEqual(self.plan.status, AIPlan.Status.APPROVED)

    def test_executed_plan_cannot_execute_again(self):
        self.plan.status = AIPlan.Status.APPROVED
        self.plan.save(update_fields=['status'])

        execute_ai_plan(
            user=self.owner,
            plan_id=self.plan.id,
        )

        with self.assertRaises(ValidationError):
            execute_ai_plan(
                user=self.owner,
                plan_id=self.plan.id,
            )

        self.assertEqual(Project.objects.count(), 1)
