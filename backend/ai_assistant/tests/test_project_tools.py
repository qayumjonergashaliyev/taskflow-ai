
from django.test import TestCase
from rest_framework.exceptions import ValidationError

from users.models import User
from workspaces.models import Workspace, WorkspaceMembership
from ai_assistant.tools.project_tools import prepare_create_project


class PrepareCreateProjectTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='testpass123',
        )
        self.member = User.objects.create_user(
            username='member',
            email='member@example.com',
            password='testpass123',
        )
        self.outsider = User.objects.create_user(
            username='outsider',
            email='outsider@example.com',
            password='testpass123',
        )

        self.workspace = Workspace.objects.create(
            name='Test Workspace',
            owner=self.owner,
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.member,
            role=WorkspaceMembership.Role.MEMBER,
        )

    def test_owner_can_prepare_project(self):
        result = prepare_create_project(
            user=self.owner,
            workspace_id=self.workspace.id,
            name='Test Project',
        )

        self.assertEqual(result, {
            'action_type': 'create_project',
            'workspace_id': self.workspace.id,
            'name': 'Test Project',
            'description': '',
        })

    def test_member_can_prepare_project(self):
        result = prepare_create_project(
            user=self.member,
            workspace_id=self.workspace.id,
            name='Member Project',
            description='Project description',
        )

        self.assertEqual(result['action_type'], 'create_project')
        self.assertEqual(result['workspace_id'], self.workspace.id)
        self.assertEqual(result['name'], 'Member Project')
        self.assertEqual(result['description'], 'Project description')

    def test_name_and_description_are_stripped(self):
        result = prepare_create_project(
            user=self.owner,
            workspace_id=self.workspace.id,
            name='  My Project  ',
            description='  Some description  ',
        )

        self.assertEqual(result['name'], 'My Project')
        self.assertEqual(result['description'], 'Some description')

    def test_description_defaults_to_empty_string(self):
        result = prepare_create_project(
            user=self.owner,
            workspace_id=self.workspace.id,
            name='Project',
        )

        self.assertEqual(result['description'], '')

    def test_invalid_workspace_id_boolean(self):
        with self.assertRaises(ValidationError):
            prepare_create_project(
                user=self.owner,
                workspace_id=True,
                name='Project',
            )

    def test_invalid_workspace_id_string(self):
        with self.assertRaises(ValidationError):
            prepare_create_project(
                user=self.owner,
                workspace_id=str(self.workspace.id),
                name='Project',
            )

    def test_invalid_workspace_id_zero(self):
        with self.assertRaises(ValidationError):
            prepare_create_project(
                user=self.owner,
                workspace_id=0,
                name='Project',
            )

    def test_invalid_workspace_id_negative(self):
        with self.assertRaises(ValidationError):
            prepare_create_project(
                user=self.owner,
                workspace_id=-1,
                name='Project',
            )

    def test_empty_name(self):
        with self.assertRaises(ValidationError):
            prepare_create_project(
                user=self.owner,
                workspace_id=self.workspace.id,
                name='',
            )

    def test_whitespace_name(self):
        with self.assertRaises(ValidationError):
            prepare_create_project(
                user=self.owner,
                workspace_id=self.workspace.id,
                name='   ',
            )

    def test_non_string_name(self):
        with self.assertRaises(ValidationError):
            prepare_create_project(
                user=self.owner,
                workspace_id=self.workspace.id,
                name=123,
            )

    def test_name_exceeds_max_length(self):
        with self.assertRaises(ValidationError):
            prepare_create_project(
                user=self.owner,
                workspace_id=self.workspace.id,
                name='A' * 151,
            )

    def test_name_at_max_length_is_valid(self):
        result = prepare_create_project(
            user=self.owner,
            workspace_id=self.workspace.id,
            name='A' * 150,
        )

        self.assertEqual(len(result['name']), 150)

    def test_non_string_description(self):
        with self.assertRaises(ValidationError):
            prepare_create_project(
                user=self.owner,
                workspace_id=self.workspace.id,
                name='Project',
                description=123,
            )

    def test_outsider_cannot_access_workspace(self):
        with self.assertRaises(ValidationError):
            prepare_create_project(
                user=self.outsider,
                workspace_id=self.workspace.id,
                name='Project',
            )

    def test_nonexistent_workspace(self):
        with self.assertRaises(ValidationError):
            prepare_create_project(
                user=self.owner,
                workspace_id=999999,
                name='Project',
            )
