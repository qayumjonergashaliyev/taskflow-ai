
from django.test import SimpleTestCase, override_settings
from rest_framework.exceptions import APIException

from ai_assistant.providers.factory import (
    get_ai_provider,
    AIProviderConfigurationError,
)
from ai_assistant.providers.mock import MockAIProvider


class GetAIProviderTests(SimpleTestCase):

    @override_settings(AI_PROVIDER='mock')
    def test_returns_mock_provider(self):
        provider = get_ai_provider()

        self.assertIsInstance(provider, MockAIProvider)

    @override_settings(AI_PROVIDER='openai')
    def test_returns_openai_provider(self):
        from ai_assistant.providers.openai import OpenAIProvider

        provider = get_ai_provider()

        self.assertIsInstance(provider, OpenAIProvider)

    @override_settings(AI_PROVIDER='invalid')
    def test_invalid_provider_raises_configuration_error(self):
        with self.assertRaises(AIProviderConfigurationError):
            get_ai_provider()

    def test_configuration_error_status_code(self):
        error = AIProviderConfigurationError()

        self.assertEqual(error.status_code, 500)

    def test_configuration_error_default_detail(self):
        error = AIProviderConfigurationError()

        self.assertEqual(
            str(error.detail),
            'Invalid AI provider configuration.'
        )

    def test_configuration_error_is_api_exception(self):
        error = AIProviderConfigurationError()

        self.assertIsInstance(error, APIException)
