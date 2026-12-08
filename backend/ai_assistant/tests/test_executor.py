
from unittest.mock import patch

from django.test import TestCase
from rest_framework.exceptions import ValidationError

from users.models import User
from workspaces.models import Workspace
from projects.models import Project
from tasks.models import Task

from ai_assistant.tools.executor import (
    validate_positive_id,
    validate_string,
    validate_action_fields,
    execute_create_project,
    execute_create_task,
    execute_action,
    EXECUTOR_REGISTRY,
)


class ExecutorTestBase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='executor_user',
            email='executor@example.com',
            password='testpass123',
        )

        self.other_user = User.objects.create_user(
            username='other_user',
            email='other@example.com',
            password='testpass123',
        )

        self.workspace = Workspace.objects.create(
            name='Test Workspace',
            owner=self.user,
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Test Project',
            created_by=self.user,
        )

    def project_action(self, **overrides):
        action = {
            'action_type': 'create_project',
            'workspace_id': self.workspace.id,
            'name': 'New Project',
        }
        action.update(overrides)
        return action

    def task_action(self, **overrides):
        action = {
            'action_type': 'create_task',
            'project_id': self.project.id,
            'title': 'New Task',
        }
        action.update(overrides)
        return action


class ValidatePositiveIdTests(TestCase):

    def test_valid_positive_integer(self):
        self.assertIsNone(validate_positive_id(10, 'id'))

    def test_zero_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_positive_id(0, 'id')

    def test_negative_integer_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_positive_id(-1, 'id')

    def test_boolean_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_positive_id(True, 'id')

    def test_string_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_positive_id('10', 'id')

    def test_float_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_positive_id(1.5, 'id')

    def test_error_contains_field_name(self):
        with self.assertRaises(ValidationError) as context:
            validate_positive_id(0, 'workspace_id')

        self.assertIn('workspace_id', context.exception.detail)


class ValidateStringTests(TestCase):

    def test_valid_string_is_trimmed(self):
        result = validate_string('  Hello  ', 'name')
        self.assertEqual(result, 'Hello')

    def test_non_string_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_string(123, 'name')

    def test_empty_string_is_invalid_by_default(self):
        with self.assertRaises(ValidationError):
            validate_string('   ', 'name')

    def test_empty_string_allowed(self):
        result = validate_string(
            '   ',
            'description',
            allow_empty=True,
        )
        self.assertEqual(result, '')

    def test_max_length_is_respected(self):
        result = validate_string(
            'Hello',
            'name',
            max_length=5,
        )
        self.assertEqual(result, 'Hello')

    def test_exceeding_max_length_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_string(
                'Hello!',
                'name',
                max_length=5,
            )

    def test_error_contains_field_name(self):
        with self.assertRaises(ValidationError) as context:
            validate_string('', 'title')

        self.assertIn('title', context.exception.detail)


class ValidateActionFieldsTests(TestCase):

    def test_valid_fields(self):
        action = {
            'name': 'Project',
            'description': 'Description',
        }

        self.assertIsNone(
            validate_action_fields(
                action,
                required_fields={'name'},
                optional_fields={'description'},
            )
        )

    def test_missing_required_fields(self):
        with self.assertRaises(ValidationError) as context:
            validate_action_fields(
                {'description': 'Test'},
                required_fields={'name'},
                optional_fields={'description'},
            )

        self.assertIn(
            'missing_fields',
            context.exception.detail,
        )

    def test_unknown_fields(self):
        with self.assertRaises(ValidationError) as context:
            validate_action_fields(
                {
                    'name': 'Project',
                    'unknown': 'value',
                },
                required_fields={'name'},
                optional_fields=set(),
            )

        self.assertIn(
            'unknown_fields',
            context.exception.detail,
        )

    def test_missing_and_unknown_fields_together(self):
        with self.assertRaises(ValidationError) as context:
            validate_action_fields(
                {'unknown': 'value'},
                required_fields={'name'},
                optional_fields=set(),
            )

        self.assertIn(
            'missing_fields',
            context.exception.detail,
        )


class ExecuteCreateProjectTests(ExecutorTestBase):

    @patch('ai_assistant.tools.executor.create_project')
    def test_success(self, mock_create_project):
        expected = object()
        mock_create_project.return_value = expected

        result = execute_create_project(
            user=self.user,
            action=self.project_action(),
        )

        self.assertIs(result, expected)
        mock_create_project.assert_called_once_with(
            user=self.user,
            workspace_id=self.workspace.id,
            name='New Project',
            description='',
        )

    @patch('ai_assistant.tools.executor.create_project')
    def test_description_is_trimmed(self, mock_create_project):
        execute_create_project(
            user=self.user,
            action=self.project_action(
                description='  Project description  ',
            ),
        )

        self.assertEqual(
            mock_create_project.call_args.kwargs['description'],
            'Project description',
        )

    def test_missing_required_field(self):
        action = {
            'action_type': 'create_project',
            'name': 'Project',
        }

        with self.assertRaises(ValidationError):
            execute_create_project(
                user=self.user,
                action=action,
            )

    def test_unknown_field(self):
        with self.assertRaises(ValidationError):
            execute_create_project(
                user=self.user,
                action=self.project_action(extra='value'),
            )

    def test_invalid_workspace_id(self):
        with self.assertRaises(ValidationError):
            execute_create_project(
                user=self.user,
                action=self.project_action(workspace_id=True),
            )

    def test_invalid_name_type(self):
        with self.assertRaises(ValidationError):
            execute_create_project(
                user=self.user,
                action=self.project_action(name=123),
            )

    def test_empty_name(self):
        with self.assertRaises(ValidationError):
            execute_create_project(
                user=self.user,
                action=self.project_action(name='   '),
            )

    def test_name_exceeds_max_length(self):
        with self.assertRaises(ValidationError):
            execute_create_project(
                user=self.user,
                action=self.project_action(name='A' * 151),
            )

    def test_description_exceeds_max_length(self):
        with self.assertRaises(ValidationError):
            execute_create_project(
                user=self.user,
                action=self.project_action(
                    description='A' * 5001,
                ),
            )

    def test_invalid_description_type(self):
        with self.assertRaises(ValidationError):
            execute_create_project(
                user=self.user,
                action=self.project_action(description=123),
            )


class ExecuteCreateTaskTests(ExecutorTestBase):

    @patch('ai_assistant.tools.executor.create_task')
    def test_success(self, mock_create_task):
        expected = object()
        mock_create_task.return_value = expected

        result = execute_create_task(
            user=self.user,
            action=self.task_action(),
        )

        self.assertIs(result, expected)
        mock_create_task.assert_called_once_with(
            user=self.user,
            validated_data={
                'project': self.project,
                'title': 'New Task',
                'description': '',
                'priority': Task.Priority.MEDIUM,
            },
        )

    @patch('ai_assistant.tools.executor.create_task')
    def test_custom_priority(self, mock_create_task):
        priority = Task.Priority.HIGH

        execute_create_task(
            user=self.user,
            action=self.task_action(priority=priority),
        )

        self.assertEqual(
            mock_create_task.call_args.kwargs[
                'validated_data'
            ]['priority'],
            priority,
        )

    @patch('ai_assistant.tools.executor.create_task')
    def test_description_is_trimmed(self, mock_create_task):
        execute_create_task(
            user=self.user,
            action=self.task_action(
                description='  Task description  ',
            ),
        )

        self.assertEqual(
            mock_create_task.call_args.kwargs[
                'validated_data'
            ]['description'],
            'Task description',
        )

    def test_missing_required_field(self):
        action = {
            'action_type': 'create_task',
            'title': 'Task',
        }

        with self.assertRaises(ValidationError):
            execute_create_task(
                user=self.user,
                action=action,
            )

    def test_unknown_field(self):
        with self.assertRaises(ValidationError):
            execute_create_task(
                user=self.user,
                action=self.task_action(extra='value'),
            )

    def test_invalid_project_id(self):
        with self.assertRaises(ValidationError):
            execute_create_task(
                user=self.user,
                action=self.task_action(project_id=0),
            )

    def test_invalid_title_type(self):
        with self.assertRaises(ValidationError):
            execute_create_task(
                user=self.user,
                action=self.task_action(title=123),
            )

    def test_empty_title(self):
        with self.assertRaises(ValidationError):
            execute_create_task(
                user=self.user,
                action=self.task_action(title='  '),
            )

    def test_title_exceeds_max_length(self):
        with self.assertRaises(ValidationError):
            execute_create_task(
                user=self.user,
                action=self.task_action(title='A' * 256),
            )

    def test_invalid_description_type(self):
        with self.assertRaises(ValidationError):
            execute_create_task(
                user=self.user,
                action=self.task_action(description=123),
            )

    def test_description_exceeds_max_length(self):
        with self.assertRaises(ValidationError):
            execute_create_task(
                user=self.user,
                action=self.task_action(
                    description='A' * 5001,
                ),
            )

    def test_non_string_priority(self):
        with self.assertRaises(ValidationError):
            execute_create_task(
                user=self.user,
                action=self.task_action(priority=123),
            )

    def test_invalid_priority(self):
        with self.assertRaises(ValidationError):
            execute_create_task(
                user=self.user,
                action=self.task_action(priority='INVALID'),
            )

    def test_project_not_found(self):
        with self.assertRaises(ValidationError):
            execute_create_task(
                user=self.user,
                action=self.task_action(project_id=999999),
            )

    def test_project_access_denied(self):
        with self.assertRaises(ValidationError):
            execute_create_task(
                user=self.other_user,
                action=self.task_action(),
            )


class ExecuteActionTests(ExecutorTestBase):

    def test_registry_contains_supported_actions(self):
        self.assertIn('create_project', EXECUTOR_REGISTRY)
        self.assertIn('create_task', EXECUTOR_REGISTRY)

    def test_non_dict_action(self):
        with self.assertRaises(ValidationError):
            execute_action(
                user=self.user,
                action='invalid',
            )

    def test_none_action(self):
        with self.assertRaises(ValidationError):
            execute_action(
                user=self.user,
                action=None,
            )

    def test_missing_action_type(self):
        with self.assertRaises(ValidationError):
            execute_action(
                user=self.user,
                action={'name': 'Project'},
            )

    def test_non_string_action_type(self):
        with self.assertRaises(ValidationError):
            execute_action(
                user=self.user,
                action={'action_type': 123},
            )

    def test_empty_action_type(self):
        with self.assertRaises(ValidationError):
            execute_action(
                user=self.user,
                action={'action_type': ''},
            )

    def test_whitespace_action_type(self):
        with self.assertRaises(ValidationError):
            execute_action(
                user=self.user,
                action={'action_type': '   '},
            )

    def test_action_type_with_surrounding_spaces(self):
        with self.assertRaises(ValidationError):
            execute_action(
                user=self.user,
                action={'action_type': ' create_task '},
            )

    def test_unsupported_action(self):
        with self.assertRaises(ValidationError):
            execute_action(
                user=self.user,
                action={'action_type': 'delete_project'},
            )

    def test_dispatches_create_project(self):
        expected = object()

        with patch.dict(
            EXECUTOR_REGISTRY,
            {'create_project': lambda **kwargs: expected},
        ):
            result = execute_action(
                user=self.user,
                action=self.project_action(),
            )

        self.assertIs(result, expected)

    def test_dispatches_create_task(self):
        expected = object()

        with patch.dict(
            EXECUTOR_REGISTRY,
            {'create_task': lambda **kwargs: expected},
        ):
            result = execute_action(
                user=self.user,
                action=self.task_action(),
            )

        self.assertIs(result, expected)