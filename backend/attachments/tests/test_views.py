
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIRequestFactory, force_authenticate
from rest_framework import status

from attachments.views import (
    AttachmentListCreateView,
    AttachmentDetailView,
)
from attachments.models import Attachment
from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project
from tasks.models import Task


User = get_user_model()


class AttachmentViewTests(TestCase):

    def setUp(self):
        self.factory = APIRequestFactory()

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

    def create_file(self, name='test.txt'):
        return SimpleUploadedFile(
            name,
            b'Test attachment content',
            content_type='text/plain'
        )

    def create_attachment(self, task=None, uploaded_by=None):
        return Attachment.objects.create(
            task=task or self.task,
            uploaded_by=uploaded_by or self.member,
            file=self.create_file(),
            original_name='test.txt',
            file_size=23,
        )

    def test_list_view_returns_user_attachments(self):
        attachment = self.create_attachment()

        request = self.factory.get('/api/v1/attachments/')
        force_authenticate(request, user=self.member)

        response = AttachmentListCreateView.as_view()(request)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], attachment.id)

    def test_list_view_filters_by_task_id(self):
        attachment = self.create_attachment()

        another_task = Task.objects.create(
            project=self.project,
            title='Another Task',
            created_by=self.owner
        )

        self.create_attachment(task=another_task)

        request = self.factory.get(
            '/api/v1/attachments/',
            {'task': self.task.id}
        )
        force_authenticate(request, user=self.member)

        response = AttachmentListCreateView.as_view()(request)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], attachment.id)

    def test_list_view_requires_authentication(self):
        request = self.factory.get('/api/v1/attachments/')

        response = AttachmentListCreateView.as_view()(request)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_create_view_creates_attachment(self):
        request = self.factory.post(
            '/api/v1/attachments/',
            {
                'task': self.task.id,
                'file': self.create_file(),
            },
            format='multipart'
        )
        force_authenticate(request, user=self.member)

        response = AttachmentListCreateView.as_view()(request)

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )
        self.assertEqual(Attachment.objects.count(), 1)

    def test_create_view_rejects_invalid_data(self):
        request = self.factory.post(
            '/api/v1/attachments/',
            {},
            format='multipart'
        )
        force_authenticate(request, user=self.member)

        response = AttachmentListCreateView.as_view()(request)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_detail_view_returns_attachment(self):
        attachment = self.create_attachment()

        request = self.factory.get(
            f'/api/v1/attachments/{attachment.id}/'
        )
        force_authenticate(request, user=self.member)

        response = AttachmentDetailView.as_view()(
            request,
            pk=attachment.id
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], attachment.id)

    def test_detail_view_returns_404_for_other_users_attachment(self):
        attachment = self.create_attachment()

        request = self.factory.get(
            f'/api/v1/attachments/{attachment.id}/'
        )
        force_authenticate(request, user=self.outsider)

        response = AttachmentDetailView.as_view()(
            request,
            pk=attachment.id
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_detail_view_returns_404_for_nonexistent_attachment(self):
        request = self.factory.get('/api/v1/attachments/999999/')
        force_authenticate(request, user=self.member)

        response = AttachmentDetailView.as_view()(
            request,
            pk=999999
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_view_deletes_attachment(self):
        attachment = self.create_attachment()

        request = self.factory.delete(
            f'/api/v1/attachments/{attachment.id}/'
        )
        force_authenticate(request, user=self.member)

        response = AttachmentDetailView.as_view()(
            request,
            pk=attachment.id
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            Attachment.objects.filter(id=attachment.id).exists()
        )

    def test_delete_view_rejects_unauthorized_user(self):
        attachment = self.create_attachment()

        request = self.factory.delete(
            f'/api/v1/attachments/{attachment.id}/'
        )
        force_authenticate(request, user=self.outsider)

        response = AttachmentDetailView.as_view()(
            request,
            pk=attachment.id
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(
            Attachment.objects.filter(id=attachment.id).exists()
        )

    def test_detail_view_requires_authentication(self):
        attachment = self.create_attachment()

        request = self.factory.get(
            f'/api/v1/attachments/{attachment.id}/'
        )

        response = AttachmentDetailView.as_view()(
            request,
            pk=attachment.id
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
