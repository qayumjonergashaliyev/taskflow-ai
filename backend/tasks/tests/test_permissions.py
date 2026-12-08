
from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.test import TestCase

from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project
from tasks.models import Task
from tasks.permissions import IsTaskWorkspaceMember, CanDeleteTask

User = get_user_model()


class TaskPermissionsTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='testpass123'
        )
        self.admin = User.objects.create_user(
            username='admin',
            email='admin@example.com',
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
            user=self.admin,
            role=WorkspaceMembership.Role.ADMIN
        )
        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.member,
            role=WorkspaceMembership.Role.MEMBER
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Test Project',
            created_by=self.owner
        )

        self.task = Task.objects.create(
            project=self.project,
            title='Test Task',
            created_by=self.member
        )

        self.member_request = SimpleNamespace(user=self.member)
        self.owner_request = SimpleNamespace(user=self.owner)
        self.admin_request = SimpleNamespace(user=self.admin)
        self.outsider_request = SimpleNamespace(user=self.outsider)

        self.membership_permission = IsTaskWorkspaceMember()
        self.delete_permission = CanDeleteTask()

    # IsTaskWorkspaceMember tests

    def test_workspace_owner_has_object_permission(self):
        result = self.membership_permission.has_object_permission(
            self.owner_request, None, self.task
        )
        self.assertTrue(result)

    def test_workspace_member_has_object_permission(self):
        result = self.membership_permission.has_object_permission(
            self.member_request, None, self.task
        )
        self.assertTrue(result)

    def test_non_member_has_no_object_permission(self):
        result = self.membership_permission.has_object_permission(
            self.outsider_request, None, self.task
        )
        self.assertFalse(result)

    # CanDeleteTask tests

    def test_workspace_owner_can_delete_task(self):
        result = self.delete_permission.has_object_permission(
            self.owner_request, None, self.task
        )
        self.assertTrue(result)

    def test_workspace_admin_can_delete_task(self):
        result = self.delete_permission.has_object_permission(
            self.admin_request, None, self.task
        )
        self.assertTrue(result)

    def test_task_creator_can_delete_task(self):
        result = self.delete_permission.has_object_permission(
            self.member_request, None, self.task
        )
        self.assertTrue(result)

    def test_member_cannot_delete_task_created_by_another_user(self):
        another_task = Task.objects.create(
            project=self.project,
            title='Another Task',
            created_by=self.owner
        )

        result = self.delete_permission.has_object_permission(
            self.member_request, None, another_task
        )
        self.assertFalse(result)

    def test_non_member_cannot_delete_task(self):
        result = self.delete_permission.has_object_permission(
            self.outsider_request, None, self.task
        )
        self.assertFalse(result)
