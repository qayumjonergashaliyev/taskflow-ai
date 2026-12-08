
import hashlib
import json
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.exceptions import (
    APIException,
    PermissionDenied,
    ValidationError,
)

from ai_assistant.models import (
    AIConversation,
    AIMessage,
    AIPlan,
    AIActionLog,
)
from ai_assistant.services import (
    create_conversation,
    create_message,
    create_ai_plan,
    generate_ai_plan,
    update_ai_plan_status,
    execute_ai_plan,
    calculate_actions_hash,
)


User = get_user_model()


class AIServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='service_user',
            email='service_user@example.com',
            password='test-password-123',
        )
        self.other_user = User.objects.create_user(
            username='other_service_user',
            email='other_service_user@example.com',
            password='test-password-123',
        )
        self.conversation = AIConversation.objects.create(
            user=self.user,
            title='Test conversation',
        )

    # create_conversation

    def test_create_conversation(self):
        conversation = create_conversation(
            user=self.user,
            title='New test conversation',
        )

        self.assertEqual(conversation.user, self.user)
        self.assertEqual(conversation.title, 'New test conversation')

    def test_create_conversation_uses_default_title(self):
        conversation = create_conversation(user=self.user)

        self.assertEqual(conversation.title, 'New conversation')

    # create_message

    def test_create_user_message(self):
        message = create_message(
            user=self.user,
            conversation_id=self.conversation.id,
            role=AIMessage.Role.USER,
            content='  Hello AI  ',
        )

        self.assertEqual(message.content, 'Hello AI')
        self.assertEqual(message.role, AIMessage.Role.USER)
        self.assertEqual(message.conversation, self.conversation)

    def test_create_assistant_message(self):
        message = create_message(
            user=self.user,
            conversation_id=self.conversation.id,
            role=AIMessage.Role.ASSISTANT,
            content='AI response',
        )

        self.assertEqual(message.role, AIMessage.Role.ASSISTANT)

    def test_create_message_denies_missing_conversation(self):
        with self.assertRaises(PermissionDenied):
            create_message(
                user=self.user,
                conversation_id=999999,
                role=AIMessage.Role.USER,
                content='Hello',
            )

    def test_create_message_denies_other_users_conversation(self):
        with self.assertRaises(PermissionDenied):
            create_message(
                user=self.other_user,
                conversation_id=self.conversation.id,
                role=AIMessage.Role.USER,
                content='Hello',
            )

    def test_create_message_rejects_invalid_role(self):
        with self.assertRaises(ValidationError):
            create_message(
                user=self.user,
                conversation_id=self.conversation.id,
                role='SYSTEM',
                content='Hello',
            )

    def test_create_message_rejects_empty_content(self):
        for content in ['', '   ']:
            with self.subTest(content=content):
                with self.assertRaises(ValidationError):
                    create_message(
                        user=self.user,
                        conversation_id=self.conversation.id,
                        role=AIMessage.Role.USER,
                        content=content,
                    )

    # create_ai_plan

    def test_create_ai_plan(self):
        actions = [
            {'action_type': 'create_task', 'title': 'Test task'}
        ]

        plan = create_ai_plan(
            user=self.user,
            conversation_id=self.conversation.id,
            title='  Test plan  ',
            description='Plan description',
            actions=actions,
        )

        self.assertEqual(plan.title, 'Test plan')
        self.assertEqual(plan.description, 'Plan description')
        self.assertEqual(plan.actions, actions)
        self.assertEqual(plan.created_by, self.user)
        self.assertEqual(plan.conversation, self.conversation)

    def test_create_ai_plan_with_default_description(self):
        plan = create_ai_plan(
            user=self.user,
            conversation_id=self.conversation.id,
            title='Test plan',
            actions=[],
        )

        self.assertEqual(plan.description, '')

    def test_create_ai_plan_denies_missing_conversation(self):
        with self.assertRaises(PermissionDenied):
            create_ai_plan(
                user=self.user,
                conversation_id=999999,
                title='Test plan',
                actions=[],
            )

    def test_create_ai_plan_denies_other_users_conversation(self):
        with self.assertRaises(PermissionDenied):
            create_ai_plan(
                user=self.other_user,
                conversation_id=self.conversation.id,
                title='Test plan',
                actions=[],
            )

    def test_create_ai_plan_rejects_empty_title(self):
        for title in ['', '   ']:
            with self.subTest(title=title):
                with self.assertRaises(ValidationError):
                    create_ai_plan(
                        user=self.user,
                        conversation_id=self.conversation.id,
                        title=title,
                        actions=[],
                    )

    def test_create_ai_plan_rejects_non_list_actions(self):
        with self.assertRaises(ValidationError):
            create_ai_plan(
                user=self.user,
                conversation_id=self.conversation.id,
                title='Test plan',
                actions={'action_type': 'create_task'},
            )

    # generate_ai_plan

    @patch('ai_assistant.services.get_ai_provider')
    @patch('ai_assistant.services.prepare_ai_plan')
    def test_generate_ai_plan_success(
        self,
        mock_prepare,
        mock_get_provider,
    ):
        provider = mock_get_provider.return_value
        provider.generate_plan.return_value = {
            'title': 'Generated plan',
            'description': 'Generated description',
            'actions': [{'action_type': 'create_task'}],
        }

        mock_prepare.return_value = {
            'title': 'Generated plan',
            'description': 'Generated description',
            'actions': [{'action_type': 'create_task'}],
        }

        plan = generate_ai_plan(
            user=self.user,
            conversation_id=self.conversation.id,
        )

        self.assertEqual(plan.title, 'Generated plan')
        self.assertEqual(plan.created_by, self.user)
        mock_prepare.assert_called_once()

    @patch('ai_assistant.services.get_ai_provider')
    def test_generate_ai_plan_denies_missing_conversation(
        self,
        mock_get_provider,
    ):
        with self.assertRaises(PermissionDenied):
            generate_ai_plan(
                user=self.user,
                conversation_id=999999,
            )

        mock_get_provider.assert_not_called()

    @patch('ai_assistant.services.get_ai_provider')
    def test_generate_ai_plan_denies_other_users_conversation(
        self,
        mock_get_provider,
    ):
        with self.assertRaises(PermissionDenied):
            generate_ai_plan(
                user=self.other_user,
                conversation_id=self.conversation.id,
            )

        mock_get_provider.assert_not_called()

    @patch('ai_assistant.services.get_ai_provider')
    def test_generate_ai_plan_rejects_unsupported_provider(
        self,
        mock_get_provider,
    ):
        mock_get_provider.return_value = object()

        with self.assertRaises(APIException):
            generate_ai_plan(
                user=self.user,
                conversation_id=self.conversation.id,
            )

    @patch('ai_assistant.services.get_ai_provider')
    def test_generate_ai_plan_rejects_non_dictionary_result(
        self,
        mock_get_provider,
    ):
        provider = mock_get_provider.return_value
        provider.generate_plan.return_value = 'Invalid result'

        with self.assertRaises(ValidationError):
            generate_ai_plan(
                user=self.user,
                conversation_id=self.conversation.id,
            )

    @patch('ai_assistant.services.get_ai_provider')
    def test_generate_ai_plan_rejects_invalid_title(
        self,
        mock_get_provider,
    ):
        provider = mock_get_provider.return_value
        provider.generate_plan.return_value = {
            'title': '   ',
            'description': '',
            'actions': [],
        }

        with self.assertRaises(ValidationError):
            generate_ai_plan(
                user=self.user,
                conversation_id=self.conversation.id,
            )

    @patch('ai_assistant.services.get_ai_provider')
    def test_generate_ai_plan_rejects_invalid_description(
        self,
        mock_get_provider,
    ):
        provider = mock_get_provider.return_value
        provider.generate_plan.return_value = {
            'title': 'Valid title',
            'description': 123,
            'actions': [],
        }

        with self.assertRaises(ValidationError):
            generate_ai_plan(
                user=self.user,
                conversation_id=self.conversation.id,
            )

    @patch('ai_assistant.services.prepare_ai_plan')
    @patch('ai_assistant.services.get_ai_provider')
    def test_generate_ai_plan_passes_conversation_history(
        self,
        mock_get_provider,
        mock_prepare,
    ):
        AIMessage.objects.create(
            conversation=self.conversation,
            role=AIMessage.Role.USER,
            content='Create a plan',
        )
        AIMessage.objects.create(
            conversation=self.conversation,
            role=AIMessage.Role.ASSISTANT,
            content='I will help',
        )

        provider = mock_get_provider.return_value
        provider.generate_plan.return_value = {
            'title': 'Plan',
            'description': '',
            'actions': [],
        }
        mock_prepare.return_value = {
            'title': 'Plan',
            'description': '',
            'actions': [],
        }

        generate_ai_plan(
            user=self.user,
            conversation_id=self.conversation.id,
        )

        messages = provider.generate_plan.call_args.args[0]
        self.assertEqual(
            messages,
            [
                {'role': 'user', 'content': 'Create a plan'},
                {'role': 'assistant', 'content': 'I will help'},
            ],
        )

    # update_ai_plan_status

    def create_plan(self, **kwargs):
        defaults = {
            'conversation': self.conversation,
            'created_by': self.user,
            'title': 'Test plan',
            'description': '',
            'actions': [{'action_type': 'create_task'}],
        }
        defaults.update(kwargs)
        return AIPlan.objects.create(**defaults)

    def test_update_plan_status_to_approved(self):
        plan = self.create_plan()

        updated = update_ai_plan_status(
            user=self.user,
            plan_id=plan.id,
            new_status=AIPlan.Status.APPROVED,
        )

        plan.refresh_from_db()
        self.assertEqual(updated.status, AIPlan.Status.APPROVED)
        self.assertEqual(
            plan.actions_hash,
            calculate_actions_hash(plan.actions),
        )

    def test_update_plan_status_to_rejected(self):
        plan = self.create_plan()

        updated = update_ai_plan_status(
            user=self.user,
            plan_id=plan.id,
            new_status=AIPlan.Status.REJECTED,
        )

        self.assertEqual(updated.status, AIPlan.Status.REJECTED)

    def test_update_plan_status_denies_missing_plan(self):
        with self.assertRaises(PermissionDenied):
            update_ai_plan_status(
                user=self.user,
                plan_id=999999,
                new_status=AIPlan.Status.APPROVED,
            )

    def test_update_plan_status_denies_other_users_plan(self):
        plan = self.create_plan()

        with self.assertRaises(PermissionDenied):
            update_ai_plan_status(
                user=self.other_user,
                plan_id=plan.id,
                new_status=AIPlan.Status.APPROVED,
            )

    def test_update_plan_status_rejects_non_pending_plan(self):
        plan = self.create_plan(status=AIPlan.Status.APPROVED)

        with self.assertRaises(ValidationError):
            update_ai_plan_status(
                user=self.user,
                plan_id=plan.id,
                new_status=AIPlan.Status.REJECTED,
            )

    def test_approve_plan_rejects_empty_actions(self):
        plan = self.create_plan(actions=[])

        with self.assertRaises(ValidationError):
            update_ai_plan_status(
                user=self.user,
                plan_id=plan.id,
                new_status=AIPlan.Status.APPROVED,
            )

    def test_approve_plan_rejects_non_list_actions(self):
        plan = self.create_plan(actions={'invalid': True})

        with self.assertRaises(ValidationError):
            update_ai_plan_status(
                user=self.user,
                plan_id=plan.id,
                new_status=AIPlan.Status.APPROVED,
            )

    def test_update_plan_status_rejects_invalid_status(self):
        plan = self.create_plan()

        with self.assertRaises(ValidationError):
            update_ai_plan_status(
                user=self.user,
                plan_id=plan.id,
                new_status='INVALID',
            )

    # execute_ai_plan

    def create_approved_plan(self, actions=None):
        if actions is None:
            actions = [{'action_type': 'create_task'}]

        return self.create_plan(
            status=AIPlan.Status.APPROVED,
            actions=actions,
            actions_hash=calculate_actions_hash(actions),
        )

    @patch('ai_assistant.services.execute_action')
    def test_execute_ai_plan_success(self, mock_execute):
        plan = self.create_approved_plan()
        mock_execute.return_value = SimpleNamespace(
            id=123,
            title='Created task',
        )

        result = execute_ai_plan(
            user=self.user,
            plan_id=plan.id,
        )

        plan.refresh_from_db()
        self.assertEqual(result.status, AIPlan.Status.EXECUTED)
        self.assertEqual(mock_execute.call_count, 1)

        log = AIActionLog.objects.get(plan=plan)
        self.assertEqual(log.status, AIActionLog.Status.SUCCESS)
        self.assertEqual(log.action_type, 'create_task')
        self.assertEqual(log.output_data['id'], 123)
        self.assertEqual(log.output_data['label'], 'Created task')

    @patch('ai_assistant.services.execute_action')
    def test_execute_ai_plan_uses_name_when_title_missing(
        self,
        mock_execute,
    ):
        plan = self.create_approved_plan()
        mock_execute.return_value = SimpleNamespace(
            id=456,
            name='Created project',
        )

        execute_ai_plan(user=self.user, plan_id=plan.id)

        log = AIActionLog.objects.get(plan=plan)
        self.assertEqual(
            log.output_data['label'],
            'Created project',
        )

    def test_execute_ai_plan_denies_missing_plan(self):
        with self.assertRaises(PermissionDenied):
            execute_ai_plan(user=self.user, plan_id=999999)

    def test_execute_ai_plan_denies_other_users_plan(self):
        plan = self.create_approved_plan()

        with self.assertRaises(PermissionDenied):
            execute_ai_plan(
                user=self.other_user,
                plan_id=plan.id,
            )

    def test_execute_ai_plan_rejects_non_approved_plan(self):
        plan = self.create_plan()

        with self.assertRaises(ValidationError):
            execute_ai_plan(user=self.user, plan_id=plan.id)

    def test_execute_ai_plan_rejects_missing_hash(self):
        plan = self.create_plan(
            status=AIPlan.Status.APPROVED,
            actions_hash='',
        )

        with self.assertRaises(ValidationError):
            execute_ai_plan(user=self.user, plan_id=plan.id)

    def test_execute_ai_plan_rejects_modified_actions(self):
        plan = self.create_approved_plan()
        plan.actions = [{'action_type': 'modified_action'}]
        plan.save(update_fields=['actions'])

        with self.assertRaises(ValidationError):
            execute_ai_plan(user=self.user, plan_id=plan.id)

    def test_execute_ai_plan_rejects_empty_actions(self):
        plan = self.create_approved_plan(actions=[])
        plan.actions_hash = calculate_actions_hash([])
        plan.save(update_fields=['actions_hash'])

        with self.assertRaises(ValidationError):
            execute_ai_plan(user=self.user, plan_id=plan.id)

    @patch('ai_assistant.services.execute_action')
    def test_execute_ai_plan_rejects_invalid_action_format(
        self,
        mock_execute,
    ):
        plan = self.create_approved_plan(actions=['invalid'])
        plan.actions_hash = calculate_actions_hash(plan.actions)
        plan.save(update_fields=['actions_hash'])

        with self.assertRaises(ValidationError):
            execute_ai_plan(user=self.user, plan_id=plan.id)

        mock_execute.assert_not_called()

    @patch('ai_assistant.services.execute_action')
    def test_execute_ai_plan_logs_unexpected_failure(
        self,
        mock_execute,
    ):
        plan = self.create_approved_plan()
        mock_execute.side_effect = RuntimeError('Execution failed')

        with self.assertRaisesMessage(RuntimeError, 'Execution failed'):
            execute_ai_plan(
                user=self.user,
                plan_id=plan.id,
            )

        log = AIActionLog.objects.get(plan=plan)
        self.assertEqual(log.status, AIActionLog.Status.FAILED)
        self.assertEqual(log.action_type, 'PLAN_EXECUTION')
        self.assertIn('Execution failed', log.error_message)

        plan.refresh_from_db()
        self.assertEqual(plan.status, AIPlan.Status.APPROVED)

    # calculate_actions_hash

    def test_calculate_actions_hash(self):
        actions = [{'action_type': 'create_task', 'title': 'Test'}]

        expected = hashlib.sha256(
            json.dumps(
                actions,
                sort_keys=True,
                separators=(',', ':'),
                ensure_ascii=False,
            ).encode('utf-8')
        ).hexdigest()

        self.assertEqual(calculate_actions_hash(actions), expected)

    def test_calculate_actions_hash_is_order_independent_for_dict_keys(self):
        first = [{'action_type': 'create_task', 'title': 'Test'}]
        second = [{'title': 'Test', 'action_type': 'create_task'}]

        self.assertEqual(
            calculate_actions_hash(first),
            calculate_actions_hash(second),
        )
