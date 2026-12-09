from django.test import TestCase
from django.contrib.auth import get_user_model
from workspaces.models import Workspace, WorkspaceMembership

User = get_user_model()


class WorkspaceModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='workspace_owner',
            email='workspace_owner@example.com',
            password='TestPassword123!'
        )

    def test_workspace_string_representation(self):
        workspace = Workspace.objects.create(
            name='Development Team',
            owner=self.user
        )

        self.assertEqual(str(workspace), 'Development Team')