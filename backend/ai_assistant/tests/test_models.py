from django.contrib.auth import get_user_model
from django.test import TestCase

from ai_assistant.models import (
    AIConversation,
    AIMessage,
    AIUsage,
    AIPlan,
    AIActionLog,
)

User = get_user_model()


class AIModelsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='model_test_user',
            email='model_test_user@example.com',
            password='TestPassword123!',
        )
        self.conversation = AIConversation.objects.create(
            user=self.user,
        )

    def test_conversation_string_representation(self):
        self.assertEqual(
            str(self.conversation),
            'New conversation',
        )

    def test_message_string_representation(self):
        message = AIMessage.objects.create(
            conversation=self.conversation,
            role=AIMessage.Role.USER,
            content='This is a test message longer than fifty characters.',
        )

        self.assertEqual(
            str(message),
            f'USER: {message.content[:50]}',
        )

    def test_usage_string_representation(self):
        usage = AIUsage.objects.create(
            user=self.user,
            conversation=self.conversation,
            model_name='test-model',
            prompt_tokens=10,
            completion_tokens=20,
            total_tokens=30,
        )

        self.assertEqual(
            str(usage),
            f'{self.user} - 30 tokens',
        )

    def test_plan_string_representation(self):
        plan = AIPlan.objects.create(
            conversation=self.conversation,
            created_by=self.user,
            title='Test AI plan',
        )

        self.assertEqual(str(plan), 'Test AI plan')

    def test_action_log_string_representation(self):
        plan = AIPlan.objects.create(
            conversation=self.conversation,
            created_by=self.user,
            title='Test plan',
        )
        action_log = AIActionLog.objects.create(
            plan=plan,
            action_type='create_task',
            status=AIActionLog.Status.SUCCESS,
        )

        self.assertEqual(
            str(action_log),
            'create_task - SUCCESS',
        )
