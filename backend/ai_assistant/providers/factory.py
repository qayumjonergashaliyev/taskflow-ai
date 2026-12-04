from django.conf import settings
from rest_framework.exceptions import APIException

from .mock import MockAIProvider


class AIProviderConfigurationError(APIException):
    status_code = 500
    default_detail = 'Invalid AI provider configuration.'


def get_ai_provider():

    provider_name = settings.AI_PROVIDER

    if provider_name == 'mock':
        return MockAIProvider()

    if provider_name == 'openai':
        from .openai import OpenAIProvider
        return OpenAIProvider()

    raise AIProviderConfigurationError()