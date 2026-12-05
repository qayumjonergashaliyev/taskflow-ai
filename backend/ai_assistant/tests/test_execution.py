
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.exceptions import (
    ValidationError,
    PermissionDenied,
    NotFound,
)

from ai_assistant.models import (
    AIConversation,
    AIPlan,
    AIActionLog,
)
from ai_assistant.services import (
    execute_ai_plan,
    update_ai_plan_status,
)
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

    def approve_plan(self):
        return update_ai_plan_status(
            user=self.owner,
            plan_id=self.plan.id,
            new_status=AIPlan.Status.APPROVED,
        )

    def test_pending_plan_cannot_be_executed(self):
        with self.assertRaises(ValidationError):
            execute_ai_plan(
                user=self.owner,
                plan_id=self.plan.id,
            )

        self.assertEqual(Project.objects.count(), 0)

    def test_other_user_cannot_execute_plan(self):
        self.approve_plan()

        with self.assertRaises(PermissionDenied):
            execute_ai_plan(
                user=self.other_user,
                plan_id=self.plan.id,
            )

        self.assertEqual(Project.objects.count(), 0)

    def test_approved_plan_executes_successfully(self):
        self.approve_plan()

        result = execute_ai_plan(
            user=self.owner,
            plan_id=self.plan.id,
        )

        self.assertEqual(
            result.status,
            AIPlan.Status.EXECUTED,
        )

        self.assertTrue(
            Project.objects.filter(
                workspace=self.workspace,
                name='Website Redesign',
                created_by=self.owner,
            ).exists()
        )

    def test_invalid_action_rolls_back_transaction(self):
        self.approve_plan()

        self.plan.refresh_from_db()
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

        from ai_assistant.services import calculate_actions_hash

        self.plan.actions_hash = calculate_actions_hash(
            self.plan.actions
        )
        self.plan.save(update_fields=['actions', 'actions_hash'])

        with self.assertRaises(ValidationError):
            execute_ai_plan(
                user=self.owner,
                plan_id=self.plan.id,
            )

        self.assertEqual(Project.objects.count(), 0)

        self.plan.refresh_from_db()

        self.assertEqual(
            self.plan.status,
            AIPlan.Status.APPROVED,
        )

    def test_executed_plan_cannot_execute_again(self):
        self.approve_plan()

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

    @patch(
        'ai_assistant.services.execute_action',
        side_effect=RuntimeError('Simulated execution failure'),
    )
    def test_failed_execution_creates_failed_action_log(
        self,
        mock_execute,
    ):
        self.approve_plan()

        with self.assertRaises(RuntimeError):
            execute_ai_plan(
                user=self.owner,
                plan_id=self.plan.id,
            )

        self.plan.refresh_from_db()

        self.assertEqual(
            self.plan.status,
            AIPlan.Status.APPROVED,
        )

        failed_log = AIActionLog.objects.get(
            plan=self.plan,
            status=AIActionLog.Status.FAILED,
        )

        self.assertEqual(
            failed_log.error_message,
            'Simulated execution failure',
        )

        self.assertEqual(Project.objects.count(), 0)

    def test_execution_fails_after_workspace_membership_is_revoked(self):
        membership = WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.other_user,
            role='MEMBER',
        )

        conversation = AIConversation.objects.create(
            user=self.other_user,
            title='Member project planning',
        )

        plan = AIPlan.objects.create(
            conversation=conversation,
            created_by=self.other_user,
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

        update_ai_plan_status(
            user=self.other_user,
            plan_id=plan.id,
            new_status=AIPlan.Status.APPROVED,
        )

        membership.delete()

        with self.assertRaises(NotFound):
            execute_ai_plan(
                user=self.other_user,
                plan_id=plan.id,
            )

        self.assertFalse(
            Project.objects.filter(
                name='Website Redesign',
                workspace=self.workspace,
            ).exists()
        )

    def test_modified_actions_cannot_be_executed(self):
        self.approve_plan()

        self.plan.refresh_from_db()

        # Tasdiqlangan rejadagi actionni o'zgartiramiz.
        self.plan.actions[0]['name'] = 'Modified Project'

        # Hashni ataylab yangilamaymiz.
        self.plan.save(update_fields=['actions'])

        with self.assertRaises(ValidationError):
            execute_ai_plan(
                user=self.owner,
                plan_id=self.plan.id,
            )

        # O'zgartirilgan Project yaratilmaganini tekshiramiz.
        self.assertFalse(
            Project.objects.filter(
                name='Modified Project',
                workspace=self.workspace,
            ).exists()
        )

        self.plan.refresh_from_db()

        self.assertEqual(
            self.plan.status,
            AIPlan.Status.APPROVED,
        )

