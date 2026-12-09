from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status

from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project

User = get_user_model()


class ProjectListCreateViewTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='testpass123'
        )
        self.member = User.objects.create_user(
            username='member',
            email='member@example.com',
            password='testpass123'
        )
        self.outsider = User.objects.create_user(
            username='outsider',
            email='outsider@example.com',
            password='testpass123'
        )

        self.workspace = Workspace.objects.create(
            name='Test Workspace',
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

        self.url = reverse('project-list-create')

    def test_authenticated_member_can_list_projects(self):
        Project.objects.create(
            workspace=self.workspace,
            name='Project 1',
            created_by=self.owner
        )

        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_user_cannot_see_projects_from_other_workspaces(self):
        self.client.force_authenticate(user=self.outsider)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_member_can_create_project(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(self.url, {
            'workspace': self.workspace.id,
            'name': 'New Project',
            'description': 'Test description'
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Project.objects.filter(name='New Project').exists()
        )

        project = Project.objects.get(name='New Project')
        self.assertEqual(project.created_by, self.member)

    def test_non_member_cannot_create_project(self):
        self.client.force_authenticate(user=self.outsider)

        response = self.client.post(self.url, {
            'workspace': self.workspace.id,
            'name': 'Forbidden Project',
            'description': 'Should not be created'
        })

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(
            Project.objects.filter(name='Forbidden Project').exists()
        )

    def test_unauthenticated_user_cannot_list_projects(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


class ProjectDetailViewTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='testpass123'
        )
        self.member = User.objects.create_user(
            username='member',
            email='member@example.com',
            password='testpass123'
        )
        self.outsider = User.objects.create_user(
            username='outsider',
            email='outsider@example.com',
            password='testpass123'
        )

        self.workspace = Workspace.objects.create(
            name='Test Workspace',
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
            name='Test Project',
            description='Original description',
            created_by=self.owner
        )

        self.url = reverse(
            'project-detail',
            kwargs={'pk': self.project.id}
        )

    def test_member_can_retrieve_project(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'Test Project')

    def test_member_can_update_project(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.patch(self.url, {
            'name': 'Updated Project'
        })

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.project.refresh_from_db()
        self.assertEqual(self.project.name, 'Updated Project')

    def test_member_can_delete_project(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            Project.objects.filter(id=self.project.id).exists()
        )

    def test_non_member_cannot_retrieve_project(self):
        self.client.force_authenticate(user=self.outsider)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_unauthenticated_user_cannot_retrieve_project(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_project_string_representation(self):
        project = Project(name='Website Development')
        self.assertEqual(str(project), 'Website Development')
