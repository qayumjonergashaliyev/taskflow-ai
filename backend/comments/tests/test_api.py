from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status

from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project
from tasks.models import Task
from comments.models import Comment

from django.test import override_settings

User = get_user_model()


class CommentAPITests(APITestCase):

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

        self.url = '/api/v1/comments/'

    def test_member_can_create_comment(self):
        self.client.force_authenticate(self.member)

        response = self.client.post(self.url, {
            'task': self.task.id,
            'content': 'This is a test comment.'
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.count(), 1)

    def test_member_can_list_comments(self):
        Comment.objects.create(
            task=self.task,
            author=self.owner,
            content='Existing comment'
        )

        self.client.force_authenticate(self.member)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_comment_author_can_update_comment(self):
        comment = Comment.objects.create(
            task=self.task,
            author=self.member,
            content='Old content'
        )

        self.client.force_authenticate(self.member)

        response = self.client.patch(
            f'{self.url}{comment.id}/',
            {'content': 'Updated content'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        comment.refresh_from_db()
        self.assertEqual(comment.content, 'Updated content')

    def test_other_member_cannot_update_comment(self):
        comment = Comment.objects.create(
            task=self.task,
            author=self.owner,
            content='Original content'
        )

        self.client.force_authenticate(self.member)

        response = self.client.patch(
            f'{self.url}{comment.id}/',
            {'content': 'Unauthorized update'}
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_outsider_cannot_create_comment(self):
        self.client.force_authenticate(self.outsider)

        response = self.client.post(self.url, {
            'task': self.task.id,
            'content': 'Unauthorized comment'
        })

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_empty_comment_is_rejected(self):
        self.client.force_authenticate(self.member)

        response = self.client.post(self.url, {
            'task': self.task.id,
            'content': '   '
        })

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    @override_settings(CELERY_TASK_ALWAYS_EAGER=True)
    def test_task_creator_receives_comment_notification(self):
        from notifications.models import Notification

        self.client.force_authenticate(user=self.member)

        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(
                '/api/v1/comments/',
                {
                    'task': self.task.id,
                    'content': 'This is a test comment.'
                },
                format='json'
            )

        self.assertEqual(response.status_code, 201)

        self.assertTrue(
            Notification.objects.filter(
                recipient=self.owner,
                notification_type=Notification.Type.COMMENT_ADDED,
                related_task=self.task
            ).exists()
        )

    def test_member_can_filter_comments_by_task(self):
        another_task = Task.objects.create(
            project=self.project,
            title='Another Task',
            created_by=self.owner
        )

        Comment.objects.create(
            task=self.task,
            author=self.owner,
            content='First task comment'
        )
        Comment.objects.create(
            task=another_task,
            author=self.owner,
            content='Second task comment'
        )

        self.client.force_authenticate(self.member)

        response = self.client.get(
            self.url,
            {'task': self.task.id}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['content'], 'First task comment')


    def test_member_can_delete_own_comment(self):
        comment = Comment.objects.create(
            task=self.task,
            author=self.member,
            content='Comment to delete'
        )

        self.client.force_authenticate(self.member)

        response = self.client.delete(
            f'{self.url}{comment.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Comment.objects.filter(id=comment.id).exists())
