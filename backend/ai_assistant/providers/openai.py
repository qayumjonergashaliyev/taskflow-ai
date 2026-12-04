from django.conf import settings
from openai import (
    OpenAI,
    APIConnectionError,
    APITimeoutError,
    APIStatusError,
    RateLimitError,
)

from rest_framework.exceptions import APIException


class AIProviderUnavailable(APIException):
    status_code = 503
    default_detail = 'AI service is temporarily unavailable.'


class OpenAIProvider:

    def __init__(self):
        if not settings.OPENAI_API_KEY:
            raise AIProviderUnavailable(
                'OpenAI API key is not configured.'
            )

        self.client = OpenAI(
            api_key=settings.OPENAI_API_KEY,
            timeout=30.0,
            max_retries=1,
        )

    def generate_reply(self, messages):

        try:
            response = self.client.responses.create(
                model=settings.OPENAI_MODEL,
                instructions=(
                    'You are TaskFlow AI, a helpful project '
                    'management assistant. Help users organize '
                    'projects, tasks, and workflows. '
                    'Never claim that an action was completed '
                    'unless the application confirms it.'
                ),
                input=messages,
                max_output_tokens=700,
            )

        except (
            APIConnectionError,
            APITimeoutError,
            APIStatusError,
            RateLimitError,
        ) as exc:
            raise AIProviderUnavailable() from exc

        answer = (response.output_text or '').strip()

        if not answer:
            raise AIProviderUnavailable(
                'AI returned an empty response.'
            )

        return {
            'content': answer,
            'usage': response.usage,
            'model': settings.OPENAI_MODEL,
        }