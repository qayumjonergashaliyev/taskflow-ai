
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APITestCase
from rest_framework import status

from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project
from tasks.models import Task
from attachments.models import Attachment

User = get_user_model()


class AttachmentAPITests(APITestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner',
            email='owner@test.com',
            password='TestPass123!'
        )

        self.member = User.objects.create_user(
            username='member',
            email='member@test.com',
            password='TestPass123!'
        )

        self.outsider = User.objects.create_user(
            username='outsider',
            email='outsider@test.com',
            password='TestPass123!'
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
            created_by=self.owner
        )

        self.task = Task.objects.create(
            project=self.project,
            title='Test Task',
            created_by=self.owner
        )

        self.url = '/api/v1/attachments/'

    def create_file(self, name='test.txt', content=b'Test file content'):
        return SimpleUploadedFile(
            name,
            content,
            content_type='text/plain'
        )

    def test_member_can_upload_attachment(self):
        self.client.force_authenticate(self.member)

        response = self.client.post(
            self.url,
            {
                'task': self.task.id,
                'file': self.create_file()
            },
            format='multipart'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Attachment.objects.count(), 1)

    def test_member_can_list_attachments(self):
        self.client.force_authenticate(self.member)

        response = self.client.post(
            self.url,
            {
                'task': self.task.id,
                'file': self.create_file()
            },
            format='multipart'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_outsider_cannot_upload_attachment(self):
        self.client.force_authenticate(self.outsider)

        response = self.client.post(
            self.url,
            {
                'task': self.task.id,
                'file': self.create_file()
            },
            format='multipart'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_invalid_file_extension_is_rejected(self):
        self.client.force_authenticate(self.member)

        response = self.client.post(
            self.url,
            {
                'task': self.task.id,
                'file': self.create_file('test.exe')
            },
            format='multipart'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_file_over_10mb_is_rejected(self):
        self.client.force_authenticate(self.member)

        large_content = b'x' * (10 * 1024 * 1024 + 1)

        response = self.client.post(
            self.url,
            {
                'task': self.task.id,
                'file': self.create_file(
                    'large.txt',
                    large_content
                )
            },
            format='multipart'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
