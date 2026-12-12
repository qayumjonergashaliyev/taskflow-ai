
from django.conf import settings
from django.db import transaction
from rest_framework.exceptions import APIException

from .models import AIMessage, AIUsage
from .providers.factory import get_ai_provider


class AIProviderUnavailable(APIException):
    status_code = 503
    default_detail = 'AI service is temporarily unavailable.'


def generate_ai_reply(*, conversation):
    provider = get_ai_provider()

    history = list(
        conversation.messages.filter(
            role__in=[
                AIMessage.Role.USER,
                AIMessage.Role.ASSISTANT,
            ]
        )
        .order_by('-created_at')
        .values('role', 'content')[:20]
    )

    history.reverse()

    messages = [
        {
            'role': (
                'user'
                if item['role'] == AIMessage.Role.USER
                else 'assistant'
            ),
            'content': item['content'],
        }
        for item in history
    ]

    result = provider.generate_reply(messages)

    # Mock provider string, OpenAI provider dictionary qaytaradi.
    if isinstance(result, dict):
        answer = result.get('content')
        usage = result.get('usage')
        model_name = result.get('model', settings.OPENAI_MODEL)

        if not isinstance(answer, str):
            raise AIProviderUnavailable(
                'AI returned an invalid response.'
            )

        answer = answer.strip()

    elif isinstance(result, str):
        answer = result.strip()
        usage = None
        model_name = 'mock'

    if not answer:
        raise AIProviderUnavailable(
            'AI returned an empty response.'
        )

    with transaction.atomic():
        assistant_message = AIMessage.objects.create(
            conversation=conversation,
            role=AIMessage.Role.ASSISTANT,
            content=answer,
        )

        if usage:
            AIUsage.objects.create(
                user=conversation.user,
                conversation=conversation,
                model_name=model_name,
                prompt_tokens=usage.input_tokens,
                completion_tokens=usage.output_tokens,
                total_tokens=usage.total_tokens,
            )

    return assistant_message
