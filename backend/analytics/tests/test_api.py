from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status

from users.models import User
from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project
from tasks.models import Task


class AnalyticsAPITests(APITestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username='analytics_owner',
            email='analytics_owner@example.com',
            password='TestPass123!'
        )

        self.member = User.objects.create_user(
            username='analytics_member',
            email='analytics_member@example.com',
            password='TestPass123!'
        )

        self.outsider = User.objects.create_user(
            username='analytics_outsider',
            email='analytics_outsider@example.com',
            password='TestPass123!'
        )

        self.workspace = Workspace.objects.create(
            name='Analytics Workspace',
            owner=self.owner
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.owner,
            role='ADMIN'
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.member,
            role='MEMBER'
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Analytics Project',
            created_by=self.owner
        )

        self.task = Task.objects.create(
            project=self.project,
            title='Completed task',
            created_by=self.owner,
            status='DONE'
        )

        self.url = '/api/v1/analytics/overview/'

    def test_member_can_view_analytics(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data['tasks']['total'], 1)
        self.assertEqual(response.data['tasks']['completed'], 1)
        self.assertEqual(response.data['completion_rate'], 100.0)

    def test_outsider_sees_only_empty_statistics(self):
        self.client.force_authenticate(user=self.outsider)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data['tasks']['total'], 0)
        self.assertEqual(response.data['projects']['total'], 0)

    def test_workspace_filter(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            self.url,
            {'workspace_id': self.workspace.id}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data['tasks']['total'], 1)

    def test_invalid_workspace_id(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            self.url,
            {'workspace_id': 'invalid'}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_unauthenticated_user_cannot_view_analytics(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_invalid_zero_workspace_id_returns_400(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.get(
            self.url,
            {'workspace_id': '0'}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
        self.assertIn('workspace_id', response.data)