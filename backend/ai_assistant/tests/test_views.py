
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework.exceptions import APIException

from ai_assistant.models import (
    AIConversation,
    AIMessage,
    AIPlan,
    AIActionLog,
)

User = get_user_model()


class AIViewsTests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.user = User.objects.create_user(
            username='view_user',
            email='view_user@example.com',
            password='test-password-123',
        )
        self.other_user = User.objects.create_user(
            username='other_view_user',
            email='other_view_user@example.com',
            password='test-password-123',
        )

        self.client.force_authenticate(user=self.user)

        self.conversation = AIConversation.objects.create(
            user=self.user,
            title='Test conversation',
        )

        self.other_conversation = AIConversation.objects.create(
            user=self.other_user,
            title='Other conversation',
        )

    # Authentication

    def test_conversations_requires_authentication(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(
            reverse('ai-conversations')
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # AIConversationListCreateView

    def test_list_conversations(self):
        response = self.client.get(
            reverse('ai-conversations')
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['title'],
            'Test conversation',
        )

    def test_list_conversations_excludes_other_users(self):
        response = self.client.get(
            reverse('ai-conversations')
        )

        conversation_ids = [item['id'] for item in response.data]

        self.assertIn(self.conversation.id, conversation_ids)
        self.assertNotIn(self.other_conversation.id, conversation_ids)

    def test_create_conversation(self):
        response = self.client.post(
            reverse('ai-conversations'),
            {'title': 'New conversation'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'New conversation')

        conversation = AIConversation.objects.get(
            id=response.data['id']
        )
        self.assertEqual(conversation.user, self.user)

    def test_create_conversation_uses_default_title(self):
        response = self.client.post(
            reverse('ai-conversations'),
            {},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'New conversation')

    # AIConversationMessageView GET

    def test_get_conversation_messages(self):
        AIMessage.objects.create(
            conversation=self.conversation,
            role=AIMessage.Role.USER,
            content='Hello',
        )

        response = self.client.get(
            reverse(
                'ai-conversation-messages',
                kwargs={'conversation_id': self.conversation.id},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['content'], 'Hello')

    def test_get_messages_returns_404_for_missing_conversation(self):
        response = self.client.get(
            reverse(
                'ai-conversation-messages',
                kwargs={'conversation_id': 999999},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_get_messages_denies_other_users_conversation(self):
        response = self.client.get(
            reverse(
                'ai-conversation-messages',
                kwargs={
                    'conversation_id': self.other_conversation.id,
                },
            )
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # AIConversationMessageView POST

    @patch('ai_assistant.views.generate_ai_reply')
    def test_post_message_success(self, mock_generate):
        mock_generate.return_value = AIMessage.objects.create(
            conversation=self.conversation,
            role=AIMessage.Role.ASSISTANT,
            content='AI response',
        )

        response = self.client.post(
            reverse(
                'ai-conversation-messages',
                kwargs={'conversation_id': self.conversation.id},
            ),
            {'content': 'Hello AI'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            response.data['user_message']['content'],
            'Hello AI',
        )
        self.assertEqual(
            response.data['assistant_message']['content'],
            'AI response',
        )

        mock_generate.assert_called_once()

    @patch('ai_assistant.views.generate_ai_reply')
    def test_post_message_trims_content(self, mock_generate):
        mock_generate.return_value = AIMessage.objects.create(
            conversation=self.conversation,
            role=AIMessage.Role.ASSISTANT,
            content='Response',
        )

        response = self.client.post(
            reverse(
                'ai-conversation-messages',
                kwargs={'conversation_id': self.conversation.id},
            ),
            {'content': '  Hello AI  '},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            response.data['user_message']['content'],
            'Hello AI',
        )

    def test_post_message_rejects_empty_content(self):
        response = self.client.post(
            reverse(
                'ai-conversation-messages',
                kwargs={'conversation_id': self.conversation.id},
            ),
            {'content': '   '},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_post_message_rejects_missing_content(self):
        response = self.client.post(
            reverse(
                'ai-conversation-messages',
                kwargs={'conversation_id': self.conversation.id},
            ),
            {},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_post_message_returns_403_for_missing_conversation(self):
        response = self.client.post(
            reverse(
                'ai-conversation-messages',
                kwargs={'conversation_id': 999999},
            ),
            {'content': 'Hello'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    @patch('ai_assistant.views.generate_ai_reply')
    def test_post_message_deletes_user_message_when_ai_fails(
        self,
        mock_generate,
    ):
        mock_generate.side_effect = APIException('AI unavailable')

        initial_count = AIMessage.objects.filter(
            conversation=self.conversation
        ).count()

        response = self.client.post(
            reverse(
                'ai-conversation-messages',
                kwargs={'conversation_id': self.conversation.id},
            ),
            {'content': 'Hello AI'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(
            AIMessage.objects.filter(
                conversation=self.conversation
            ).count(),
            initial_count,
        )

    # AIPlanListView

    def create_plan(self, user=None, conversation=None):
        user = user or self.user
        conversation = conversation or self.conversation

        return AIPlan.objects.create(
            conversation=conversation,
            created_by=user,
            title='Test plan',
            description='Description',
            actions=[],
        )

    def test_list_plans(self):
        self.create_plan()
        self.create_plan(
            user=self.other_user,
            conversation=self.other_conversation,
        )

        response = self.client.get(reverse('ai-plans'))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Test plan')

    def test_list_plans_requires_authentication(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(reverse('ai-plans'))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # AIPlanActionView

    @patch('ai_assistant.views.update_ai_plan_status')
    def test_approve_plan(self, mock_update):
        plan = self.create_plan()
        mock_update.return_value = plan

        response = self.client.post(
            reverse(
                'ai-plan-action',
                kwargs={'plan_id': plan.id, 'action': 'approve'},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_update.assert_called_once()

    @patch('ai_assistant.views.update_ai_plan_status')
    def test_reject_plan(self, mock_update):
        plan = self.create_plan()
        mock_update.return_value = plan

        response = self.client.post(
            reverse(
                'ai-plan-action',
                kwargs={'plan_id': plan.id, 'action': 'reject'},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_update.assert_called_once()

    @patch('ai_assistant.views.execute_ai_plan')
    def test_execute_plan(self, mock_execute):
        plan = self.create_plan()
        mock_execute.return_value = plan

        response = self.client.post(
            reverse(
                'ai-plan-action',
                kwargs={'plan_id': plan.id, 'action': 'execute'},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_execute.assert_called_once_with(
            user=self.user,
            plan_id=plan.id,
        )

    def test_plan_action_rejects_invalid_action(self):
        plan = self.create_plan()

        response = self.client.post(
            reverse(
                'ai-plan-action',
                kwargs={'plan_id': plan.id, 'action': 'invalid'},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # AIGeneratePlanView

    @patch('ai_assistant.views.generate_ai_plan')
    def test_generate_plan_success(self, mock_generate):
        plan = self.create_plan()
        mock_generate.return_value = plan

        response = self.client.post(
            reverse(
                'ai-generate-plan',
                kwargs={'conversation_id': self.conversation.id},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'Test plan')

        mock_generate.assert_called_once_with(
            user=self.user,
            conversation_id=self.conversation.id,
        )

    def test_generate_plan_returns_404_for_missing_conversation(self):
        response = self.client.post(
            reverse(
                'ai-generate-plan',
                kwargs={'conversation_id': 999999},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_generate_plan_returns_404_for_other_users_conversation(self):
        response = self.client.post(
            reverse(
                'ai-generate-plan',
                kwargs={
                    'conversation_id': self.other_conversation.id,
                },
            )
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # AIActionLogListView

    @patch('ai_assistant.views.get_user_action_logs')
    def test_list_all_action_logs(self, mock_logs):
        mock_logs.return_value = AIActionLog.objects.none()

        response = self.client.get(reverse('ai-action-logs'))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_logs.assert_called_once_with(self.user)

    @patch('ai_assistant.views.get_plan_action_logs')
    def test_list_plan_action_logs(self, mock_logs):
        mock_logs.return_value = AIActionLog.objects.none()

        response = self.client.get(
            reverse(
                'ai-plan-action-logs',
                kwargs={'plan_id': 123},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_logs.assert_called_once_with(
            user=self.user,
            plan_id=123,
        )
