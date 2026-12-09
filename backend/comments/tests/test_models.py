
from django.contrib.auth import get_user_model
from django.test import TestCase

from comments.models import Comment
from projects.models import Project
from tasks.models import Task
from workspaces.models import Workspace, WorkspaceMembership

User = get_user_model()


class CommentModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='comment_model_user',
            email='comment_model_user@example.com',
            password='TestPassword123!',
        )

        self.workspace = Workspace.objects.create(
            name='Test Workspace',
            owner=self.user,
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.user,
            role='ADMIN',
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Test Project',
            created_by=self.user,
        )

        self.task = Task.objects.create(
            project=self.project,
            title='Test Task',
            created_by=self.user,
        )

    def test_comment_string_representation(self):
        comment = Comment.objects.create(
            task=self.task,
            author=self.user,
            content='Test comment',
        )

        self.assertEqual(
            str(comment),
            f'Comment by {self.user} on {self.task}',
        )
