
from types import SimpleNamespace
from unittest.mock import patch

from django.test import TestCase, override_settings
from rest_framework.exceptions import APIException

from ai_assistant.ai_service import (
    AIProviderUnavailable,
    generate_ai_reply,
)
from ai_assistant.models import AIConversation, AIMessage, AIUsage
from django.contrib.auth import get_user_model


User = get_user_model()


class GenerateAIReplyTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='ai_test_user',
            email='ai_test_user@example.com',
            password='test-password-123',
        )
        self.conversation = AIConversation.objects.create(
            user=self.user,
        )

    @patch('ai_assistant.ai_service.get_ai_provider')
    def test_generates_reply_with_mock_provider(self, mock_get_provider):
        provider = mock_get_provider.return_value
        provider.generate_reply.return_value = 'Hello from AI'

        result = generate_ai_reply(conversation=self.conversation)

        self.assertEqual(result.content, 'Hello from AI')
        self.assertEqual(result.role, AIMessage.Role.ASSISTANT)
        self.assertEqual(result.conversation, self.conversation)

        provider.generate_reply.assert_called_once_with([])

    @patch('ai_assistant.ai_service.get_ai_provider')
    def test_generates_reply_with_openai_provider(self, mock_get_provider):
        provider = mock_get_provider.return_value
        provider.generate_reply.return_value = {
            'content': 'OpenAI response',
            'usage': SimpleNamespace(
                input_tokens=10,
                output_tokens=20,
                total_tokens=30,
            ),
            'model': 'test-model',
        }

        result = generate_ai_reply(conversation=self.conversation)

        self.assertEqual(result.content, 'OpenAI response')

        usage = AIUsage.objects.get(conversation=self.conversation)
        self.assertEqual(usage.user, self.user)
        self.assertEqual(usage.model_name, 'test-model')
        self.assertEqual(usage.prompt_tokens, 10)
        self.assertEqual(usage.completion_tokens, 20)
        self.assertEqual(usage.total_tokens, 30)

    @patch('ai_assistant.ai_service.get_ai_provider')
    def test_does_not_create_usage_when_usage_is_missing(
        self, mock_get_provider
    ):
        provider = mock_get_provider.return_value
        provider.generate_reply.return_value = {
            'content': 'Response without usage',
            'usage': None,
            'model': 'test-model',
        }

        result = generate_ai_reply(conversation=self.conversation)

        self.assertEqual(result.content, 'Response without usage')
        self.assertFalse(
            AIUsage.objects.filter(conversation=self.conversation).exists()
        )

    @patch('ai_assistant.ai_service.get_ai_provider')
    def test_uses_default_model_when_model_is_missing(
        self, mock_get_provider
    ):
        provider = mock_get_provider.return_value
        provider.generate_reply.return_value = {
            'content': 'Response',
            'usage': None,
        }

        with override_settings(OPENAI_MODEL='default-test-model'):
            result = generate_ai_reply(conversation=self.conversation)

        self.assertEqual(result.content, 'Response')

    @patch('ai_assistant.ai_service.get_ai_provider')
    def test_raises_error_when_string_response_is_empty(
        self, mock_get_provider
    ):
        provider = mock_get_provider.return_value
        provider.generate_reply.return_value = '   '

        with self.assertRaises(AIProviderUnavailable) as context:
            generate_ai_reply(conversation=self.conversation)

        self.assertEqual(context.exception.status_code, 503)
        self.assertFalse(
            AIMessage.objects.filter(
                conversation=self.conversation,
                role=AIMessage.Role.ASSISTANT,
            ).exists()
        )

    @patch('ai_assistant.ai_service.get_ai_provider')
    def test_raises_error_when_dictionary_content_is_empty(
        self, mock_get_provider
    ):
        provider = mock_get_provider.return_value
        provider.generate_reply.return_value = {
            'content': '   ',
            'usage': None,
            'model': 'test-model',
        }

        with self.assertRaises(AIProviderUnavailable):
            generate_ai_reply(conversation=self.conversation)

    @patch('ai_assistant.ai_service.get_ai_provider')
    def test_passes_conversation_history_in_chronological_order(
        self, mock_get_provider
    ):
        AIMessage.objects.create(
            conversation=self.conversation,
            role=AIMessage.Role.USER,
            content='First message',
        )
        AIMessage.objects.create(
            conversation=self.conversation,
            role=AIMessage.Role.ASSISTANT,
            content='Second message',
        )

        provider = mock_get_provider.return_value
        provider.generate_reply.return_value = 'Final response'

        generate_ai_reply(conversation=self.conversation)

        messages = provider.generate_reply.call_args.args[0]
        self.assertEqual(
            messages,
            [
                {'role': 'user', 'content': 'First message'},
                {'role': 'assistant', 'content': 'Second message'},
            ],
        )

    @patch('ai_assistant.ai_service.get_ai_provider')
    def test_ignores_non_conversation_roles(self, mock_get_provider):
        AIMessage.objects.create(
            conversation=self.conversation,
            role=AIMessage.Role.USER,
            content='User message',
        )

        provider = mock_get_provider.return_value
        provider.generate_reply.return_value = 'Response'

        generate_ai_reply(conversation=self.conversation)

        messages = provider.generate_reply.call_args.args[0]
        self.assertEqual(
            messages,
            [{'role': 'user', 'content': 'User message'}],
        )

    @patch('ai_assistant.ai_service.get_ai_provider')
    def test_only_uses_last_20_messages(self, mock_get_provider):
        for index in range(25):
            AIMessage.objects.create(
                conversation=self.conversation,
                role=AIMessage.Role.USER,
                content=f'Message {index}',
            )

        provider = mock_get_provider.return_value
        provider.generate_reply.return_value = 'Response'

        generate_ai_reply(conversation=self.conversation)

        messages = provider.generate_reply.call_args.args[0]
        self.assertEqual(len(messages), 20)
        self.assertEqual(messages[0]['content'], 'Message 5')
        self.assertEqual(messages[-1]['content'], 'Message 24')

    def test_ai_provider_unavailable_exception_properties(self):
        error = AIProviderUnavailable()

        self.assertEqual(error.status_code, 503)
        self.assertIsInstance(error, APIException)
        self.assertEqual(
            str(error.detail),
            'AI service is temporarily unavailable.',
        )

    @patch('ai_assistant.ai_service.get_ai_provider')
    def test_provider_exception_is_propagated(self, mock_get_provider):
        provider = mock_get_provider.return_value
        provider.generate_reply.side_effect = RuntimeError('Provider failed')

        with self.assertRaisesMessage(RuntimeError, 'Provider failed'):
            generate_ai_reply(conversation=self.conversation)
