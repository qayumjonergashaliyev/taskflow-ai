from types import SimpleNamespace

from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory

from attachments.permissions import IsAttachmentWorkspaceMember
from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project
from tasks.models import Task
from attachments.models import Attachment

User = get_user_model()


class AttachmentPermissionTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner",
            email="owner@test.com",
            password="TestPass123!"
        )

        self.member = User.objects.create_user(
            username="member",
            email="member@test.com",
            password="TestPass123!"
        )

        self.outsider = User.objects.create_user(
            username="outsider",
            email="outsider@test.com",
            password="TestPass123!"
        )

        self.workspace = Workspace.objects.create(
            name="Test Workspace",
            owner=self.owner
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.member,
            role="MEMBER"
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name="Test Project",
            created_by=self.owner
        )

        self.task = Task.objects.create(
            project=self.project,
            title="Test Task",
            created_by=self.owner
        )

        self.attachment = Attachment.objects.create(
            task=self.task,
            uploaded_by=self.member,
            file="attachments/test.txt",
            file_size=100
        )

        self.permission = IsAttachmentWorkspaceMember()
        self.factory = APIRequestFactory()
        self.view = SimpleNamespace()

    def check_permission(self, user):
        request = self.factory.get("/")
        request.user = user

        return self.permission.has_object_permission(
            request,
            self.view,
            self.attachment
        )

    def test_workspace_owner_has_permission(self):
        self.assertTrue(
            self.check_permission(self.owner)
        )

    def test_workspace_member_has_permission(self):
        self.assertTrue(
            self.check_permission(self.member)
        )

    def test_outsider_has_no_permission(self):
        self.assertFalse(
            self.check_permission(self.outsider)
        )
