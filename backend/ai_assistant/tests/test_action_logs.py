
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from ai_assistant.models import (
    AIConversation,
    AIPlan,
    AIActionLog,
)
from workspaces.models import Workspace, WorkspaceMembership

User = get_user_model()


class AIActionLogAPITests(APITestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username='log_owner',
            email='log_owner@example.com',
            password='TestPassword123!',
        )

        self.other_user = User.objects.create_user(
            username='log_other',
            email='log_other@example.com',
            password='TestPassword123!',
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
            title='Test conversation',
        )

        self.plan = AIPlan.objects.create(
            conversation=self.conversation,
            created_by=self.owner,
            title='Test plan',
            description='Test description',
            actions=[],
        )

        self.action_log = AIActionLog.objects.create(
            plan=self.plan,
            action_type='create_task',
            input_data={
                'title': 'Test task',
            },
            output_data={
                'id': 1,
                'label': 'Test task',
            },
            status=AIActionLog.Status.SUCCESS,
        )

        self.url = (
            f'/api/v1/ai/plans/{self.plan.id}/action-logs/'
        )

    def test_owner_can_view_action_logs(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['action_type'],
            'create_task',
        )

    def test_other_user_cannot_view_action_logs(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)

    def test_error_message_is_in_api_response(self):
        self.action_log.status = AIActionLog.Status.FAILED
        self.action_log.error_message = 'Simulated error'
        self.action_log.save(
            update_fields=['status', 'error_message']
        )

        self.client.force_authenticate(user=self.owner)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data[0]['error_message'],
            'Simulated error',
        )

    def test_unauthenticated_user_cannot_view_logs(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 401)
