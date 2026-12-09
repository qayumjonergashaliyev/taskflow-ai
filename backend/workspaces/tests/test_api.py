from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from workspaces.models import Workspace, WorkspaceMembership
from notifications.models import Notification
from unittest.mock import patch

User = get_user_model()


class WorkspaceAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.owner = User.objects.create_user(
            username="owner",
            email="owner@example.com",
            password="test-password-123"
        )
        self.member = User.objects.create_user(
            username="member",
            email="member@example.com",
            password="test-password-123"
        )
        self.other_user = User.objects.create_user(
            username="other",
            email="other@example.com",
            password="test-password-123"
        )

        self.workspace = Workspace.objects.create(
            name="Test Workspace",
            owner=self.owner
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.owner,
            role=WorkspaceMembership.Role.ADMIN
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.member,
            role=WorkspaceMembership.Role.MEMBER
        )

        self.url = f"/api/v1/workspaces/{self.workspace.id}/members/"

    def test_list_only_user_workspaces(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.get("/api/v1/workspaces/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_create_workspace_and_owner_becomes_admin(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.post(
            "/api/v1/workspaces/",
            {"name": "New Workspace"},
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        workspace = Workspace.objects.get(name="New Workspace")

        membership = WorkspaceMembership.objects.get(
            workspace=workspace,
            user=self.other_user
        )

        self.assertEqual(membership.role, WorkspaceMembership.Role.ADMIN)

    def test_get_workspace_members(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)

    def test_non_member_cannot_view_members(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 403)

    def test_workspace_not_found(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.get("/api/v1/workspaces/99999/members/")

        self.assertEqual(response.status_code, 404)

    def test_admin_can_add_member(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            self.url,
            {"user": self.other_user.id},
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        self.assertTrue(
            WorkspaceMembership.objects.filter(
                workspace=self.workspace,
                user=self.other_user
            ).exists()
        )

    def test_member_cannot_add_member(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            self.url,
            {"user": self.other_user.id},
            format="json"
        )

        self.assertEqual(response.status_code, 403)

    def test_user_not_found(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            self.url,
            {"user": 99999},
            format="json"
        )

        self.assertEqual(response.status_code, 404)

    def test_duplicate_member_returns_400(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            self.url,
            {"user": self.member.id},
            format="json"
        )

        self.assertEqual(response.status_code, 400)

    @patch("notifications.services.create_notification_task.delay")
    def test_new_member_receives_notification(self, mock_delay):
        self.client.force_authenticate(user=self.owner)

        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(
                self.url,
                {"user": self.other_user.id},
                format="json"
            )

        self.assertEqual(response.status_code, 201)

        mock_delay.assert_called_once()

        self.assertEqual(
            mock_delay.call_args.kwargs["recipient_id"],
            self.other_user.id
        )

        self.assertEqual(
            mock_delay.call_args.kwargs["notification_type"],
            Notification.Type.MEMBER_ADDED
        )

    def test_add_member_to_nonexistent_workspace(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            "/api/v1/workspaces/99999/members/",
            {"user": self.other_user.id},
            format="json"
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.data["detail"],
            "Workspace not found."
        )