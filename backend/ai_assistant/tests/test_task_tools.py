from django.test import TestCase
from rest_framework.exceptions import ValidationError

from users.models import User
from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project
from tasks.models import Task
from ai_assistant.tools.task_tools import prepare_create_task


class PrepareCreateTaskTests(TestCase):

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

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Test Project',
            created_by=self.owner
        )

        self.valid_data = {
            'user': self.owner,
            'project_id': self.project.id,
            'title': 'Test Task',
        }

    def test_prepare_task_success(self):
        result = prepare_create_task(**self.valid_data)

        self.assertEqual(result['action_type'], 'create_task')
        self.assertEqual(result['project_id'], self.project.id)
        self.assertEqual(result['title'], 'Test Task')
        self.assertEqual(result['description'], '')
        self.assertEqual(result['priority'], Task.Priority.MEDIUM)

    def test_prepare_task_with_member(self):
        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.member,
            role='MEMBER'
        )

        result = prepare_create_task(
            **{**self.valid_data, 'user': self.member}
        )

        self.assertEqual(result['project_id'], self.project.id)

    def test_prepare_task_with_string_project_id(self):
        result = prepare_create_task(
            **{
                **self.valid_data,
                'project_id': str(self.project.id)
            }
        )

        self.assertEqual(result['project_id'], self.project.id)

    def test_prepare_task_strips_title_and_description(self):
        result = prepare_create_task(
            **{
                **self.valid_data,
                'title': '  Test Task  ',
                'description': '  Task description  ',
            }
        )

        self.assertEqual(result['title'], 'Test Task')
        self.assertEqual(result['description'], 'Task description')

    def test_prepare_task_with_valid_priority(self):
        for priority in Task.Priority.values:
            with self.subTest(priority=priority):
                result = prepare_create_task(
                    **{
                        **self.valid_data,
                        'priority': priority
                    }
                )

                self.assertEqual(result['priority'], priority)

    def test_rejects_invalid_project_ids(self):
        invalid_ids = [
            None, True, False, 0, -1, 1.5, 'abc', '', '1.5'
        ]

        for project_id in invalid_ids:
            with self.subTest(project_id=project_id):
                with self.assertRaises(ValidationError):
                    prepare_create_task(
                        **{
                            **self.valid_data,
                            'project_id': project_id
                        }
                    )

    def test_rejects_empty_title(self):
        for title in ['', '   ', None, 123]:
            with self.subTest(title=title):
                with self.assertRaises(ValidationError):
                    prepare_create_task(
                        **{
                            **self.valid_data,
                            'title': title
                        }
                    )

    def test_rejects_title_too_long(self):
        long_title = 'A' * (
            Task._meta.get_field('title').max_length + 1
        )

        with self.assertRaises(ValidationError):
            prepare_create_task(
                **{
                    **self.valid_data,
                    'title': long_title
                }
            )

    def test_rejects_non_string_description(self):
        with self.assertRaises(ValidationError):
            prepare_create_task(
                **{
                    **self.valid_data,
                    'description': 123
                }
            )

    def test_rejects_non_string_priority(self):
        with self.assertRaises(ValidationError):
            prepare_create_task(
                **{
                    **self.valid_data,
                    'priority': 123
                }
            )

    def test_rejects_invalid_priority(self):
        with self.assertRaises(ValidationError):
            prepare_create_task(
                **{
                    **self.valid_data,
                    'priority': 'SUPER_HIGH'
                }
            )

    def test_rejects_nonexistent_project(self):
        with self.assertRaises(ValidationError):
            prepare_create_task(
                **{
                    **self.valid_data,
                    'project_id': 999999
                }
            )

    def test_rejects_outsider(self):
        with self.assertRaises(ValidationError):
            prepare_create_task(
                **{
                    **self.valid_data,
                    'user': self.outsider
                }
            )