from django.contrib.auth import get_user_model
from django.test import TestCase

from comments.models import Comment
from comments.selectors import (
    get_user_comments,
    get_task_comments,
)
from projects.models import Project
from tasks.models import Task
from workspaces.models import Workspace, WorkspaceMembership

User = get_user_model()


class CommentSelectorTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='selector_user',
            email='selector_user@example.com',
            password='TestPassword123!',
        )

        self.workspace = Workspace.objects.create(
            name='Selector Workspace',
            owner=self.user,
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.user,
            role='ADMIN',
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Selector Project',
            created_by=self.user,
        )

        self.task = Task.objects.create(
            project=self.project,
            title='Selector Task',
            created_by=self.user,
        )

        self.comment = Comment.objects.create(
            task=self.task,
            author=self.user,
            content='Selector comment',
        )

    def test_get_user_comments(self):
        comments = get_user_comments(self.user)

        self.assertEqual(list(comments), [self.comment])

    def test_get_task_comments(self):
        comments = get_task_comments(
            self.user,
            self.task.id,
        )

        self.assertEqual(list(comments), [self.comment])

    def test_get_task_comments_returns_empty_for_other_task(self):
        comments = get_task_comments(
            self.user,
            999999,
        )

        self.assertEqual(comments.count(), 0)
