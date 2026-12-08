
from django.test import TestCase
from django.contrib.auth import get_user_model

from workspaces.models import Workspace
from projects.models import Project
from tasks.models import Task
from tasks.filters import filter_tasks

User = get_user_model()


class FilterTasksTests(TestCase):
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

        self.workspace = Workspace.objects.create(
            name='Test Workspace',
            owner=self.owner
        )

        self.project1 = Project.objects.create(
            workspace=self.workspace,
            name='Project One',
            created_by=self.owner
        )
        self.project2 = Project.objects.create(
            workspace=self.workspace,
            name='Project Two',
            created_by=self.owner
        )

        self.task1 = Task.objects.create(
            project=self.project1,
            title='Django API',
            description='Build REST API',
            created_by=self.owner,
            assigned_to=self.member,
            status=Task.Status.TODO,
            priority=Task.Priority.HIGH
        )

        self.task2 = Task.objects.create(
            project=self.project1,
            title='React frontend',
            description='Create user interface',
            created_by=self.owner,
            assigned_to=self.owner,
            status=Task.Status.IN_PROGRESS,
            priority=Task.Priority.LOW
        )

        self.task3 = Task.objects.create(
            project=self.project2,
            title='Database setup',
            description='Configure PostgreSQL',
            created_by=self.owner,
            assigned_to=self.member,
            status=Task.Status.DONE,
            priority=Task.Priority.URGENT
        )

        self.queryset = Task.objects.all()

    def test_filter_by_project(self):
        result = filter_tasks(
            self.queryset,
            {'project': self.project1.id}
        )

        self.assertEqual(result.count(), 2)
        self.assertTrue(all(
            task.project_id == self.project1.id for task in result
        ))

    def test_filter_by_status(self):
        result = filter_tasks(
            self.queryset,
            {'status': Task.Status.TODO}
        )

        self.assertEqual(list(result), [self.task1])

    def test_filter_by_priority(self):
        result = filter_tasks(
            self.queryset,
            {'priority': Task.Priority.URGENT}
        )

        self.assertEqual(list(result), [self.task3])

    def test_filter_by_assigned_to(self):
        result = filter_tasks(
            self.queryset,
            {'assigned_to': self.member.id}
        )

        self.assertEqual(result.count(), 2)

    def test_search_by_title(self):
        result = filter_tasks(
            self.queryset,
            {'search': 'django'}
        )

        self.assertEqual(list(result), [self.task1])

    def test_search_by_description(self):
        result = filter_tasks(
            self.queryset,
            {'search': 'postgresql'}
        )

        self.assertEqual(list(result), [self.task3])

    def test_search_is_case_insensitive(self):
        result = filter_tasks(
            self.queryset,
            {'search': 'DJANGO'}
        )

        self.assertEqual(list(result), [self.task1])

    def test_filter_by_multiple_parameters(self):
        result = filter_tasks(
            self.queryset,
            {
                'project': self.project1.id,
                'status': Task.Status.TODO,
                'priority': Task.Priority.HIGH,
                'assigned_to': self.member.id,
            }
        )

        self.assertEqual(list(result), [self.task1])

    def test_allowed_ordering(self):
        result = filter_tasks(
            self.queryset,
            {'ordering': 'title'}
        )

        self.assertEqual(
            list(result),
            [self.task3, self.task1, self.task2]
        )

    def test_descending_ordering(self):
        result = filter_tasks(
            self.queryset,
            {'ordering': '-title'}
        )

        self.assertEqual(
            list(result),
            [self.task2, self.task1, self.task3]
        )

    def test_invalid_ordering_is_ignored(self):
        result = filter_tasks(
            self.queryset,
            {'ordering': 'invalid_field'}
        )

        self.assertEqual(
            list(result),
            list(self.queryset)
        )

    def test_empty_parameters_return_queryset(self):
        result = filter_tasks(self.queryset, {})

        self.assertEqual(result.count(), 3)

    def test_empty_filter_values_are_ignored(self):
        result = filter_tasks(
            self.queryset,
            {
                'project': '',
                'status': '',
                'priority': '',
                'assigned_to': '',
                'search': '',
                'ordering': '',
            }
        )

        self.assertEqual(result.count(), 3)
