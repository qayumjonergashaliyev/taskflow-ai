from django.test import TestCase

from users.models import User
from workspaces.models import Workspace, WorkspaceMembership

from ai_assistant.models import AIConversation, AIMessage, AIPlan
from ai_assistant.services import generate_ai_plan


class AIPlanGenerationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='plan_user',
            email='plan@example.com',
            password='TestPassword123!',
        )

        self.workspace = Workspace.objects.create(
            name='AI Workspace',
            owner=self.user,
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.user,
            role=WorkspaceMembership.Role.ADMIN,
        )

        self.conversation = AIConversation.objects.create(
            user=self.user,
            title='Project planning',
        )

    def test_generate_project_plan(self):
        AIMessage.objects.create(
            conversation=self.conversation,
            role=AIMessage.Role.USER,
            content=(
                f'Create a project called Website Redesign '
                f'in workspace {self.workspace.id}'
            ),
        )

        plan = generate_ai_plan(
            user=self.user,
            conversation_id=self.conversation.id,
        )

        self.assertIsInstance(plan, AIPlan)
        self.assertEqual(plan.status, AIPlan.Status.PENDING)
        self.assertEqual(len(plan.actions), 1)
        self.assertEqual(
            plan.actions[0]['action_type'],
            'create_project',
        )

    def test_generated_plan_is_not_executed(self):
        AIMessage.objects.create(
            conversation=self.conversation,
            role=AIMessage.Role.USER,
            content=(
                f'Create a project called Website Redesign '
                f'in workspace {self.workspace.id}'
            ),
        )

        plan = generate_ai_plan(
            user=self.user,
            conversation_id=self.conversation.id,
        )

        self.assertEqual(plan.status, AIPlan.Status.PENDING)
        self.assertFalse(plan.action_logs.exists())

    def test_user_cannot_generate_plan_for_other_conversation(self):
        other_user = User.objects.create_user(
            username='other_user',
            email='other@example.com',
            password='TestPassword123!',
        )

        with self.assertRaises(Exception):
            generate_ai_plan(
                user=other_user,
                conversation_id=self.conversation.id,
            )
