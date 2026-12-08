
import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from attachments.models import Attachment
from attachments.services import (
    create_attachment,
    delete_attachment,
    MAX_FILE_SIZE,
    ALLOWED_EXTENSIONS,
)
from projects.models import Project
from tasks.models import Task
from workspaces.models import Workspace, WorkspaceMembership


User = get_user_model()


class AttachmentServiceTests(TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.settings_override = override_settings(
            MEDIA_ROOT=self.temp_dir.name
        )
        self.settings_override.enable()

        self.addCleanup(self.settings_override.disable)
        self.addCleanup(self.temp_dir.cleanup)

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

        self.other_member = User.objects.create_user(
            username='other_member',
            email='other@test.com',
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

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.other_member,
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

    def create_file(self, name='test.txt', content=b'Test content'):
        return SimpleUploadedFile(
            name,
            content,
            content_type='text/plain'
        )

    def create_attachment(self, uploaded_by=None):
        uploaded_by = uploaded_by or self.member

        return create_attachment(
            user=uploaded_by,
            task_id=self.task.id,
            uploaded_file=self.create_file()
        )

    def test_create_attachment_successfully(self):
        uploaded_file = self.create_file('document.pdf')

        attachment = create_attachment(
            user=self.member,
            task_id=self.task.id,
            uploaded_file=uploaded_file
        )

        self.assertIsInstance(attachment, Attachment)
        self.assertEqual(attachment.task, self.task)
        self.assertEqual(attachment.uploaded_by, self.member)
        self.assertEqual(attachment.original_name, 'document.pdf')
        self.assertEqual(attachment.file_size, len(b'Test content'))
        self.assertTrue(attachment.file.name)

    def test_create_attachment_for_nonexistent_task_raises_not_found(self):
        with self.assertRaises(NotFound):
            create_attachment(
                user=self.member,
                task_id=999999,
                uploaded_file=self.create_file()
            )

    def test_non_member_cannot_create_attachment(self):
        with self.assertRaises(PermissionDenied):
            create_attachment(
                user=self.outsider,
                task_id=self.task.id,
                uploaded_file=self.create_file()
            )

        self.assertEqual(Attachment.objects.count(), 0)

    def test_all_allowed_extensions_are_accepted(self):
        for extension in ALLOWED_EXTENSIONS:
            with self.subTest(extension=extension):
                uploaded_file = self.create_file(
                    f'test{extension}'
                )

                attachment = create_attachment(
                    user=self.member,
                    task_id=self.task.id,
                    uploaded_file=uploaded_file
                )

                self.assertEqual(
                    Path(attachment.original_name).suffix.lower(),
                    extension
                )

    def test_extension_check_is_case_insensitive(self):
        attachment = create_attachment(
            user=self.member,
            task_id=self.task.id,
            uploaded_file=self.create_file('document.PDF')
        )

        self.assertEqual(attachment.original_name, 'document.PDF')

    def test_disallowed_extension_raises_validation_error(self):
        with self.assertRaises(ValidationError):
            create_attachment(
                user=self.member,
                task_id=self.task.id,
                uploaded_file=self.create_file('malware.exe')
            )

        self.assertEqual(Attachment.objects.count(), 0)

    def test_file_larger_than_10mb_is_rejected(self):
        large_content = b'x' * (MAX_FILE_SIZE + 1)

        with self.assertRaises(ValidationError):
            create_attachment(
                user=self.member,
                task_id=self.task.id,
                uploaded_file=self.create_file(
                    'large.txt',
                    large_content
                )
            )

        self.assertEqual(Attachment.objects.count(), 0)

    def test_file_exactly_10mb_is_accepted(self):
        content = b'x' * MAX_FILE_SIZE

        attachment = create_attachment(
            user=self.member,
            task_id=self.task.id,
            uploaded_file=self.create_file('exact.txt', content)
        )

        self.assertEqual(attachment.file_size, MAX_FILE_SIZE)

    def test_uploaded_user_can_delete_own_attachment(self):
        attachment = self.create_attachment(self.member)

        delete_attachment(
            attachment=attachment,
            user=self.member
        )

        self.assertFalse(
            Attachment.objects.filter(id=attachment.id).exists()
        )

    def test_workspace_owner_can_delete_other_users_attachment(self):
        attachment = self.create_attachment(self.member)

        delete_attachment(
            attachment=attachment,
            user=self.owner
        )

        self.assertFalse(
            Attachment.objects.filter(id=attachment.id).exists()
        )

    def test_workspace_admin_can_delete_other_users_attachment(self):
        admin = User.objects.create_user(
            username='admin',
            email='admin@test.com',
            password='TestPass123!'
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=admin,
            role='ADMIN'
        )

        attachment = self.create_attachment(self.member)

        delete_attachment(
            attachment=attachment,
            user=admin
        )

        self.assertFalse(
            Attachment.objects.filter(id=attachment.id).exists()
        )

    def test_member_cannot_delete_another_users_attachment(self):
        attachment = self.create_attachment(self.member)

        with self.assertRaises(PermissionDenied):
            delete_attachment(
                attachment=attachment,
                user=self.other_member
            )

        self.assertTrue(
            Attachment.objects.filter(id=attachment.id).exists()
        )

    def test_outsider_cannot_delete_attachment(self):
        attachment = self.create_attachment(self.member)

        with self.assertRaises(PermissionDenied):
            delete_attachment(
                attachment=attachment,
                user=self.outsider
            )

        self.assertTrue(
            Attachment.objects.filter(id=attachment.id).exists()
        )
