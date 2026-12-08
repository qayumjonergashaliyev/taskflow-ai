
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import SimpleTestCase, override_settings
from rest_framework.exceptions import APIException

from openai import (
    APIConnectionError,
    APITimeoutError,
    APIStatusError,
    RateLimitError,
)

from ai_assistant.providers.openai import (
    OpenAIProvider,
    AIProviderUnavailable,
)


def make_request():
    return SimpleNamespace(headers={})


def make_response():
    return SimpleNamespace(
        request=make_request(),
        status_code=500,
        headers={},
        history=[],
        next_request=None,
    )

class OpenAIProviderInitTests(SimpleTestCase):

    @override_settings(OPENAI_API_KEY='')
    def test_missing_api_key_raises_exception(self):
        with self.assertRaises(AIProviderUnavailable) as context:
            OpenAIProvider()

        self.assertEqual(context.exception.status_code, 503)
        self.assertEqual(
            str(context.exception.detail),
            'OpenAI API key is not configured.',
        )

    @override_settings(OPENAI_API_KEY='test-api-key')
    @patch('ai_assistant.providers.openai.OpenAI')
    def test_client_is_initialized_with_expected_config(
        self,
        mock_openai,
    ):
        provider = OpenAIProvider()

        mock_openai.assert_called_once_with(
            api_key='test-api-key',
            timeout=30.0,
            max_retries=1,
        )
        self.assertEqual(provider.client, mock_openai.return_value)

    def test_exception_is_api_exception(self):
        self.assertTrue(
            issubclass(AIProviderUnavailable, APIException)
        )


class OpenAIProviderReplyTests(SimpleTestCase):

    def setUp(self):
        self.provider = OpenAIProvider.__new__(OpenAIProvider)
        self.provider.client = Mock()

        self.messages = [
            {'role': 'user', 'content': 'Create a project'},
        ]

    @override_settings(OPENAI_MODEL='test-model')
    def test_successful_reply(self):
        usage = SimpleNamespace(
            input_tokens=10,
            output_tokens=20,
            total_tokens=30,
        )

        response = SimpleNamespace(
            output_text='  Hello from AI!  ',
            usage=usage,
        )

        self.provider.client.responses.create.return_value = response

        result = self.provider.generate_reply(self.messages)

        self.assertEqual(result['content'], 'Hello from AI!')
        self.assertEqual(result['usage'], usage)
        self.assertEqual(result['model'], 'test-model')

        self.provider.client.responses.create.assert_called_once()

    @override_settings(OPENAI_MODEL='test-model')
    def test_request_uses_expected_parameters(self):
        response = SimpleNamespace(
            output_text='Hello',
            usage=None,
        )
        self.provider.client.responses.create.return_value = response

        self.provider.generate_reply(self.messages)

        kwargs = self.provider.client.responses.create.call_args.kwargs

        self.assertEqual(kwargs['model'], 'test-model')
        self.assertEqual(kwargs['input'], self.messages)
        self.assertEqual(kwargs['max_output_tokens'], 700)
        self.assertIn('TaskFlow AI', kwargs['instructions'])

    def test_none_output_text_raises_exception(self):
        self.provider.client.responses.create.return_value = (
            SimpleNamespace(output_text=None, usage=None)
        )

        with self.assertRaises(AIProviderUnavailable) as context:
            self.provider.generate_reply(self.messages)

        self.assertEqual(
            str(context.exception.detail),
            'AI returned an empty response.',
        )

    def test_empty_output_text_raises_exception(self):
        self.provider.client.responses.create.return_value = (
            SimpleNamespace(output_text='   ', usage=None)
        )

        with self.assertRaises(AIProviderUnavailable):
            self.provider.generate_reply(self.messages)

    def test_connection_error_is_converted(self):
        error = APIConnectionError(request=make_request())

        self.provider.client.responses.create.side_effect = error

        with self.assertRaises(AIProviderUnavailable) as context:
            self.provider.generate_reply(self.messages)

        self.assertIs(context.exception.__cause__, error)

    def test_timeout_error_is_converted(self):
        error = APITimeoutError(request=make_request())

        self.provider.client.responses.create.side_effect = error

        with self.assertRaises(AIProviderUnavailable) as context:
            self.provider.generate_reply(self.messages)

        self.assertIs(context.exception.__cause__, error)

    def test_status_error_is_converted(self):
        error = APIStatusError(
            'Server error',
            response=make_response(),
            body=None,
        )

        self.provider.client.responses.create.side_effect = error

        with self.assertRaises(AIProviderUnavailable) as context:
            self.provider.generate_reply(self.messages)

        self.assertIs(context.exception.__cause__, error)

    def test_rate_limit_error_is_converted(self):
        error = RateLimitError(
            'Rate limit exceeded',
            response=make_response(),
            body=None,
        )

        self.provider.client.responses.create.side_effect = error

        with self.assertRaises(AIProviderUnavailable) as context:
            self.provider.generate_reply(self.messages)

        self.assertIs(context.exception.__cause__, error)
