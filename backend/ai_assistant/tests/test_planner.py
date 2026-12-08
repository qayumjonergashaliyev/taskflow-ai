from unittest.mock import patch, Mock

from django.test import TestCase
from rest_framework.exceptions import ValidationError

from users.models import User
from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project

from ai_assistant.tools.planner import (
    prepare_ai_action,
    prepare_ai_plan,
    MAX_ACTIONS_PER_PLAN,
)


class AIPlannerTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='planner_user',
            email='planner@example.com',
            password='TestPassword123!',
        )

        self.workspace = Workspace.objects.create(
            name='Planner Workspace',
            owner=self.user,
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.user,
            role=WorkspaceMembership.Role.ADMIN,
        )

        self.project = Project.objects.create(
            workspace=self.workspace,
            name='Existing Project',
            created_by=self.user,
        )

    def project_action(self, **overrides):
        action = {
            'action_type': 'create_project',
            'workspace_id': self.workspace.id,
            'name': 'Website Redesign',
            'description': 'Redesign website',
        }
        action.update(overrides)
        return action

    def task_action(self, **overrides):
        action = {
            'action_type': 'create_task',
            'project_id': self.project.id,
            'title': 'Build dashboard',
            'description': 'Create dashboard UI',
            'priority': 'HIGH',
        }
        action.update(overrides)
        return action

    # prepare_ai_action

    def test_prepare_create_project_action(self):
        result = prepare_ai_action(
            user=self.user,
            action_data=self.project_action(),
        )

        self.assertEqual(result['action_type'], 'create_project')
        self.assertEqual(result['name'], 'Website Redesign')

    def test_prepare_create_task_action(self):
        result = prepare_ai_action(
            user=self.user,
            action_data=self.task_action(),
        )

        self.assertEqual(result['action_type'], 'create_task')
        self.assertEqual(result['title'], 'Build dashboard')
        self.assertEqual(result['priority'], 'HIGH')

    def test_non_dict_action_is_rejected(self):
        for value in ('invalid', None, [], 123):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    prepare_ai_action(
                        user=self.user,
                        action_data=value,
                    )

    def test_unknown_action_is_rejected(self):
        with self.assertRaises(ValidationError):
            prepare_ai_action(
                user=self.user,
                action_data={
                    'action_type': 'delete_everything',
                },
            )

    def test_missing_action_type_is_rejected(self):
        with self.assertRaises(ValidationError):
            prepare_ai_action(
                user=self.user,
                action_data={
                    'name': 'Project',
                },
            )

    def test_invalid_action_type_is_rejected(self):
        with self.assertRaises(ValidationError):
            prepare_ai_action(
                user=self.user,
                action_data={
                    'action_type': 123,
                },
            )

    def test_invalid_workspace_is_rejected(self):
        with self.assertRaises(ValidationError):
            prepare_ai_action(
                user=self.user,
                action_data=self.project_action(
                    workspace_id=999999,
                ),
            )

    def test_missing_project_required_field(self):
        action = self.project_action()
        del action['name']

        with self.assertRaises(ValidationError):
            prepare_ai_action(
                user=self.user,
                action_data=action,
            )

    def test_missing_task_required_field(self):
        action = self.task_action()
        del action['priority']

        with self.assertRaises(ValidationError):
            prepare_ai_action(
                user=self.user,
                action_data=action,
            )

    def test_unknown_project_field_is_rejected(self):
        with self.assertRaises(ValidationError):
            prepare_ai_action(
                user=self.user,
                action_data=self.project_action(
                    extra_field='not allowed',
                ),
            )

    def test_unknown_task_field_is_rejected(self):
        with self.assertRaises(ValidationError):
            prepare_ai_action(
                user=self.user,
                action_data=self.task_action(
                    extra_field='not allowed',
                ),
            )

    @patch('ai_assistant.tools.planner.get_tool')
    def test_tool_not_found(self, mock_get_tool):
        mock_get_tool.return_value = None

        with self.assertRaises(ValidationError):
            prepare_ai_action(
                user=self.user,
                action_data=self.project_action(),
            )

    @patch('ai_assistant.tools.planner.get_tool')
    def test_tool_receives_correct_parameters(self, mock_get_tool):
        mock_tool = Mock(return_value={'prepared': True})
        mock_get_tool.return_value = mock_tool

        result = prepare_ai_action(
            user=self.user,
            action_data=self.project_action(),
        )

        mock_get_tool.assert_called_once_with('create_project')

        mock_tool.assert_called_once_with(
            user=self.user,
            workspace_id=self.workspace.id,
            name='Website Redesign',
            description='Redesign website',
        )

        self.assertEqual(result, {'prepared': True})

    # prepare_ai_plan

    def test_prepare_valid_plan(self):
        result = prepare_ai_plan(
            user=self.user,
            title='  Website Plan  ',
            description='  Plan description  ',
            actions=[self.project_action()],
        )

        self.assertEqual(result['title'], 'Website Plan')
        self.assertEqual(result['description'], 'Plan description')
        self.assertEqual(len(result['actions']), 1)

    def test_empty_plan_is_rejected(self):
        with self.assertRaises(ValidationError):
            prepare_ai_plan(
                user=self.user,
                title='Empty Plan',
                description='No actions',
                actions=[],
            )

    def test_non_list_actions_is_rejected(self):
        for actions in ('invalid', None, {}, 123):
            with self.subTest(actions=actions):
                with self.assertRaises(ValidationError):
                    prepare_ai_plan(
                        user=self.user,
                        title='Plan',
                        description='Description',
                        actions=actions,
                    )

    def test_too_many_actions_are_rejected(self):
        actions = [
            self.project_action()
            for _ in range(MAX_ACTIONS_PER_PLAN + 1)
        ]

        with self.assertRaises(ValidationError):
            prepare_ai_plan(
                user=self.user,
                title='Large Plan',
                description='Too many actions',
                actions=actions,
            )

    def test_maximum_allowed_actions(self):
        actions = [
            self.project_action()
            for _ in range(MAX_ACTIONS_PER_PLAN)
        ]

        result = prepare_ai_plan(
            user=self.user,
            title='Maximum Plan',
            description='Maximum actions',
            actions=actions,
        )

        self.assertEqual(
            len(result['actions']),
            MAX_ACTIONS_PER_PLAN,
        )

    def test_empty_title_is_rejected(self):
        for title in ('', '   '):
            with self.subTest(title=title):
                with self.assertRaises(ValidationError):
                    prepare_ai_plan(
                        user=self.user,
                        title=title,
                        description='Description',
                        actions=[self.project_action()],
                    )

    def test_non_string_title_is_rejected(self):
        with self.assertRaises(ValidationError):
            prepare_ai_plan(
                user=self.user,
                title=123,
                description='Description',
                actions=[self.project_action()],
            )

    def test_title_over_200_characters_is_rejected(self):
        with self.assertRaises(ValidationError):
            prepare_ai_plan(
                user=self.user,
                title='A' * 201,
                description='Description',
                actions=[self.project_action()],
            )

    def test_title_exactly_200_characters_is_allowed(self):
        title = 'A' * 200

        result = prepare_ai_plan(
            user=self.user,
            title=title,
            description='Description',
            actions=[self.project_action()],
        )

        self.assertEqual(result['title'], title)

    def test_non_string_description_is_rejected(self):
        with self.assertRaises(ValidationError):
            prepare_ai_plan(
                user=self.user,
                title='Plan',
                description=123,
                actions=[self.project_action()],
            )

    def test_empty_description_is_allowed(self):
        result = prepare_ai_plan(
            user=self.user,
            title='Plan',
            description='',
            actions=[self.project_action()],
        )

        self.assertEqual(result['description'], '')

    def test_description_is_trimmed(self):
        result = prepare_ai_plan(
            user=self.user,
            title='Plan',
            description='  Description  ',
            actions=[self.project_action()],
        )

        self.assertEqual(result['description'], 'Description')

    def test_invalid_action_rejects_entire_plan(self):
        actions = [
            self.project_action(),
            {'action_type': 'unsupported_action'},
        ]

        with self.assertRaises(ValidationError):
            prepare_ai_plan(
                user=self.user,
                title='Invalid Plan',
                description='Contains invalid action',
                actions=actions,
            )

    def test_actions_are_prepared_in_order(self):
        first_result = {
            'action_type': 'first',
        }
        second_result = {
            'action_type': 'second',
        }

        with patch(
            'ai_assistant.tools.planner.prepare_ai_action',
            side_effect=[first_result, second_result],
        ) as mock_prepare:
            result = prepare_ai_plan(
                user=self.user,
                title='Two Actions',
                description='Test order',
                actions=[
                    self.project_action(),
                    self.task_action(),
                ],
            )

        self.assertEqual(
            result['actions'],
            [first_result, second_result],
        )
        self.assertEqual(mock_prepare.call_count, 2)
