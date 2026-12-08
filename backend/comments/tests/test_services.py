
from unittest.mock import patch

from django.test import TestCase
from rest_framework.exceptions import NotFound, PermissionDenied

from users.models import User
from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project
from tasks.models import Task
from comments.models import Comment
from comments.services import (
    ensure_task_membership,
    create_comment,
    update_comment,
    delete_comment,
)
from notifications.models import Notification


class CommentServicesTests(TestCase):

    
    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='testpass123'
        )

        self.member = User.objects.create_user(
            username='member',
            email='member@example.com',
            password='testpass123'
        )

        self.admin = User.objects.create_user(
            username='admin',
            email='admin@example.com',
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
            user=self.admin,
            role='ADMIN'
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

        self.comment = Comment.objects.create(
            task=self.task,
            author=self.member,
            content='Original comment'
        )

    # ENSURE TASK MEMBERSHIP

    def test_ensure_task_membership_success(self):
        ensure_task_membership(self.member, self.task)

    def test_ensure_task_membership_owner(self):
        ensure_task_membership(self.owner, self.task)

    def test_ensure_task_membership_denied(self):
        with self.assertRaises(PermissionDenied):
            ensure_task_membership(self.outsider, self.task)

    # CREATE COMMENT

    @patch('comments.services.create_notification')
    def test_create_comment_success(self, mock_notification):
        comment = create_comment(
            user=self.member,
            task_id=self.task.id,
            content='New comment'
        )

        self.assertEqual(comment.content, 'New comment')
        self.assertEqual(comment.author, self.member)
        self.assertEqual(comment.task, self.task)
        mock_notification.assert_called_once()

        notification_kwargs = mock_notification.call_args.kwargs
        self.assertEqual(
            notification_kwargs['recipient'],
            self.owner
        )
        self.assertEqual(
            notification_kwargs['notification_type'],
            Notification.Type.COMMENT_ADDED
        )
        self.assertEqual(
            notification_kwargs['related_task'],
            self.task
        )

    @patch('comments.services.create_notification')
    def test_task_creator_does_not_receive_own_comment_notification(
        self,
        mock_notification
    ):
        comment = create_comment(
            user=self.owner,
            task_id=self.task.id,
            content='Owner comment'
        )

        self.assertEqual(comment.author, self.owner)
        mock_notification.assert_not_called()

    def test_create_comment_task_not_found(self):
        with self.assertRaises(NotFound):
            create_comment(
                user=self.member,
                task_id=999999,
                content='Comment'
            )

    def test_create_comment_outsider_denied(self):
        with self.assertRaises(PermissionDenied):
            create_comment(
                user=self.outsider,
                task_id=self.task.id,
                content='Comment'
            )

        self.assertEqual(Comment.objects.count(), 1)

    # UPDATE COMMENT

    def test_update_comment_success(self):
        updated = update_comment(
            comment=self.comment,
            user=self.member,
            content='Updated comment'
        )

        self.assertEqual(updated.content, 'Updated comment')

        self.comment.refresh_from_db()
        self.assertEqual(
            self.comment.content,
            'Updated comment'
        )

    def test_update_comment_by_other_user_denied(self):
        with self.assertRaises(PermissionDenied):
            update_comment(
                comment=self.comment,
                user=self.owner,
                content='Unauthorized update'
            )

        self.comment.refresh_from_db()
        self.assertEqual(
            self.comment.content,
            'Original comment'
        )

    # DELETE COMMENT

    def test_delete_comment_by_author(self):
        delete_comment(
            comment=self.comment,
            user=self.member
        )

        self.assertFalse(
            Comment.objects.filter(id=self.comment.id).exists()
        )

    def test_delete_comment_by_workspace_owner(self):
        delete_comment(
            comment=self.comment,
            user=self.owner
        )

        self.assertFalse(
            Comment.objects.filter(id=self.comment.id).exists()
        )

    def test_delete_comment_by_admin(self):
        delete_comment(
            comment=self.comment,
            user=self.admin
        )

        self.assertFalse(
            Comment.objects.filter(id=self.comment.id).exists()
        )

    def test_delete_comment_by_ordinary_member_denied(self):
        another_member = User.objects.create_user(
            username='another_member',
            email='another_member@example.com',
            password='testpass123'
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=another_member,
            role='MEMBER'
        )

        with self.assertRaises(PermissionDenied):
            delete_comment(
                comment=self.comment,
                user=another_member
            )

        self.assertTrue(
            Comment.objects.filter(id=self.comment.id).exists()
        )

    def test_delete_comment_by_outsider_denied(self):
        with self.assertRaises(PermissionDenied):
            delete_comment(
                comment=self.comment,
                user=self.outsider
            )

        self.assertTrue(
            Comment.objects.filter(id=self.comment.id).exists()
        )
