from rest_framework.test import APITestCase
from rest_framework import status

from users.models import User
from ai_assistant.models import AIConversation, AIPlan


class AIAssistantAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='ai_user',
            email='ai_user@example.com',
            password='TestPass123!'
        )
        self.other_user = User.objects.create_user(
            username='other_ai_user',
            email='other@example.com',
            password='TestPass123!'
        )

        self.conversation = AIConversation.objects.create(
            user=self.user,
            title='Test AI Conversation'
        )

        self.plan = AIPlan.objects.create(
            conversation=self.conversation,
            created_by=self.user,
            title='Test AI Plan',
            description='Test plan description',
            actions=[
                {
                    'action_type': 'create_task',
                    'project_id': 1,
                    'title': 'Test task',
                }
            ],
        )

        self.conversations_url = '/api/v1/ai/conversations/'
        self.messages_url = (
            f'/api/v1/ai/conversations/{self.conversation.id}/messages/'
        )
        self.plans_url = '/api/v1/ai/plans/'

    def test_user_can_create_conversation(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.conversations_url,
            {'title': 'New AI Conversation'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            AIConversation.objects.filter(user=self.user).count(), 2
        )

    def test_user_can_send_message(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.messages_url,
            {'content': 'Create a project plan.'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_user_cannot_access_other_users_conversation(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.get(self.messages_url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_user_can_list_own_plans(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(self.plans_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_user_can_approve_own_plan(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            f'/api/v1/ai/plans/{self.plan.id}/approve/'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data['status'],
            AIPlan.Status.APPROVED
        )

    def test_user_cannot_access_other_users_plan(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.post(
            f'/api/v1/ai/plans/{self.plan.id}/approve/'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_user_cannot_access_ai_api(self):
        response = self.client.get(self.conversations_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
