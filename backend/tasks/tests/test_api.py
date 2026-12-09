from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project
from tasks.models import Task
from tasks.serializers import TaskSerializer


User = get_user_model()


class TaskAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='developer',
            email='developer@example.com',
            password='TestPassword123!'
        )

        self.workspace = Workspace.objects.create(
            name='Development',
            owner=self.user
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.user,
            role=WorkspaceMembership.Role.ADMIN
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='TaskFlow Project',
            created_by=self.user
        )

        self.client.force_authenticate(user=self.user)

        self.task = Task.objects.create(
            project=self.project,
            title='Build Dashboard',
            created_by=self.user
        )

    def test_list_tasks(self):
        response = self.client.get('/api/v1/tasks/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_task(self):
        response = self.client.post(
            '/api/v1/tasks/',
            {
                'project': self.project.id,
                'title': 'Build Authentication',
                'status': 'TODO',
                'priority': 'HIGH',
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Task.objects.filter(title='Build Authentication').exists()
        )

    def test_retrieve_task(self):
        response = self.client.get(
            f'/api/v1/tasks/{self.task.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_task(self):
        response = self.client.patch(
            f'/api/v1/tasks/{self.task.id}/',
            {'title': 'Updated Dashboard'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_change_task_status(self):
        response = self.client.patch(
            f'/api/v1/tasks/{self.task.id}/status/',
            {'status': 'IN_PROGRESS'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.task.refresh_from_db()
        self.assertEqual(self.task.status, Task.Status.IN_PROGRESS)

    def test_delete_own_task(self):
        response = self.client.delete(
            f'/api/v1/tasks/{self.task.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            Task.objects.filter(id=self.task.id).exists()
        )

    def test_task_title_with_only_spaces(self):
        serializer = TaskSerializer(data={
            'project': self.project.id,
            'title': '   ',
        })

        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)
        self.assertEqual(
            str(serializer.errors['title'][0]),
            'Task title cannot be empty.'
        )

    def test_change_status_of_nonexistent_task(self):
        response = self.client.patch(
            '/api/v1/tasks/999999/status/',
            {'status': 'IN_PROGRESS'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )
        self.assertEqual(
            response.data['detail'],
            'Task not found.'
        )