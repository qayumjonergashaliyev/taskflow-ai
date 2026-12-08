from django.test import TestCase

from users.models import User
from ai_assistant.models import (
    AIConversation,
    AIMessage,
    AIPlan,
    AIUsage,
    AIActionLog,
)
from ai_assistant.selectors import (
    get_user_conversations,
    get_conversation_by_id,
    get_conversation_messages,
    get_user_plans,
    get_plan_by_id,
    get_user_ai_usage,
    get_user_action_logs,
    get_plan_action_logs,
)


class AISelectorsTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='testpass123',
        )
        self.other_user = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='testpass123',
        )

        self.conversation = AIConversation.objects.create(
            user=self.user,
        )
        self.other_conversation = AIConversation.objects.create(
            user=self.other_user,
        )

        self.message = AIMessage.objects.create(
            conversation=self.conversation,
            role='user',
            content='Hello AI',
        )
        self.other_message = AIMessage.objects.create(
            conversation=self.other_conversation,
            role='user',
            content='Private message',
        )

        self.plan = AIPlan.objects.create(
            conversation=self.conversation,
            created_by=self.user,
        )

        self.other_plan = AIPlan.objects.create(
            conversation=self.other_conversation,
            created_by=self.other_user,
        )

        self.usage = AIUsage.objects.create(
            user=self.user,
        )
        self.other_usage = AIUsage.objects.create(
            user=self.other_user,
        )

        self.action_log = AIActionLog.objects.create(
            plan=self.plan,
        )
        self.other_action_log = AIActionLog.objects.create(
            plan=self.other_plan,
        )

    def test_get_user_conversations(self):
        result = get_user_conversations(self.user)

        self.assertEqual(list(result), [self.conversation])

    def test_get_conversation_by_id(self):
        result = get_conversation_by_id(
            user=self.user,
            conversation_id=self.conversation.id,
        )

        self.assertEqual(result, self.conversation)

    def test_get_conversation_by_id_forbidden_user(self):
        result = get_conversation_by_id(
            user=self.other_user,
            conversation_id=self.conversation.id,
        )

        self.assertIsNone(result)

    def test_get_conversation_by_id_nonexistent(self):
        result = get_conversation_by_id(
            user=self.user,
            conversation_id=999999,
        )

        self.assertIsNone(result)

    def test_get_conversation_messages(self):
        result = get_conversation_messages(
            user=self.user,
            conversation=self.conversation,
        )

        self.assertEqual(list(result), [self.message])

    def test_get_conversation_messages_forbidden_user(self):
        result = get_conversation_messages(
            user=self.other_user,
            conversation=self.conversation,
        )

        self.assertEqual(result.count(), 0)

    def test_get_user_plans(self):
        result = get_user_plans(self.user)

        self.assertEqual(list(result), [self.plan])

    def test_get_plan_by_id(self):
        result = get_plan_by_id(
            user=self.user,
            plan_id=self.plan.id,
        )

        self.assertEqual(result, self.plan)

    def test_get_plan_by_id_forbidden_user(self):
        result = get_plan_by_id(
            user=self.other_user,
            plan_id=self.plan.id,
        )

        self.assertIsNone(result)

    def test_get_plan_by_id_nonexistent(self):
        result = get_plan_by_id(
            user=self.user,
            plan_id=999999,
        )

        self.assertIsNone(result)

    def test_get_user_ai_usage(self):
        result = get_user_ai_usage(self.user)

        self.assertEqual(list(result), [self.usage])

    def test_get_user_action_logs(self):
        result = get_user_action_logs(self.user)

        self.assertEqual(list(result), [self.action_log])
        self.assertEqual(
            result.query.select_related,
            {'plan': {}},
        )

    def test_get_plan_action_logs(self):
        result = get_plan_action_logs(
            user=self.user,
            plan_id=self.plan.id,
        )

        self.assertEqual(list(result), [self.action_log])
        self.assertEqual(
            result.query.select_related,
            {'plan': {}},
        )

    def test_get_plan_action_logs_forbidden_user(self):
        result = get_plan_action_logs(
            user=self.other_user,
            plan_id=self.plan.id,
        )

        self.assertEqual(result.count(), 0)
