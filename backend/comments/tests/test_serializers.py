from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.exceptions import ValidationError

from comments.serializers import CommentSerializer
from projects.models import Project
from tasks.models import Task
from workspaces.models import Workspace

User = get_user_model()


class CommentSerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='serializer_user',
            email='serializer_user@example.com',
            password='TestPassword123!',
        )

        self.workspace = Workspace.objects.create(
            name='Serializer Workspace',
            owner=self.user,
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Serializer Project',
            created_by=self.user,
        )

        self.task = Task.objects.create(
            project=self.project,
            title='Serializer Task',
            created_by=self.user,
        )

    def test_content_is_trimmed(self):
        serializer = CommentSerializer(
            data={
                'task': self.task.id,
                'content': '  Valid comment  ',
            }
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(
            serializer.validated_data['content'],
            'Valid comment',
        )

    def test_empty_content_is_rejected(self):
        serializer = CommentSerializer(
            data={
                'task': self.task.id,
                'content': '   ',
            }
        )

        with self.assertRaises(ValidationError):
            serializer.is_valid(raise_exception=True)

    def test_content_over_5000_characters_is_rejected(self):
        serializer = CommentSerializer(
            data={
                'task': self.task.id,
                'content': 'a' * 5001,
            }
        )

        with self.assertRaises(ValidationError):
            serializer.is_valid(raise_exception=True)

    def test_content_exactly_5000_characters_is_valid(self):
        serializer = CommentSerializer(
            data={
                'task': self.task.id,
                'content': 'a' * 5000
            }
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_content_with_only_spaces_is_rejected(self):
        serializer = CommentSerializer(
            data={
                'task': self.task.id,
                'content': '     '
            }
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn('content', serializer.errors)
        self.assertEqual(
            serializer.errors['content'][0],
            'Comment cannot be empty.'
        )