from django.db import transaction
from rest_framework.exceptions import (
    APIException,
    PermissionDenied,
    ValidationError,
)

from .models import (
    AIConversation,
    AIMessage,
    AIPlan,
    AIActionLog,
)
from .selectors import get_conversation_by_id, get_plan_by_id
from .tools.executor import execute_action
from .tools.planner import prepare_ai_plan
from .providers.factory import get_ai_provider


@transaction.atomic
def create_conversation(*, user, title='New conversation'):
    return AIConversation.objects.create(
        user=user,
        title=title,
    )


@transaction.atomic
def create_message(*, user, conversation_id, role, content):
    conversation = get_conversation_by_id(
        user=user,
        conversation_id=conversation_id,
    )

    if conversation is None:
        raise PermissionDenied(
            'Conversation not found or access denied.'
        )

    if role not in [AIMessage.Role.USER, AIMessage.Role.ASSISTANT]:
        raise ValidationError('Invalid message role.')

    if not content or not content.strip():
        raise ValidationError('Message content cannot be empty.')

    return AIMessage.objects.create(
        conversation=conversation,
        role=role,
        content=content.strip(),
    )


@transaction.atomic
def create_ai_plan(
    *,
    user,
    conversation_id,
    title,
    description='',
    actions=None,
):
    conversation = get_conversation_by_id(
        user=user,
        conversation_id=conversation_id,
    )

    if conversation is None:
        raise PermissionDenied(
            'Conversation not found or access denied.'
        )

    if not title or not title.strip():
        raise ValidationError('Plan title cannot be empty.')

    if not isinstance(actions, list):
        raise ValidationError('Actions must be a list.')

    return AIPlan.objects.create(
        conversation=conversation,
        created_by=user,
        title=title.strip(),
        description=description,
        actions=actions,
    )


def generate_ai_plan(*, user, conversation_id):
    conversation = get_conversation_by_id(
        user=user,
        conversation_id=conversation_id,
    )

    if conversation is None:
        raise PermissionDenied(
            'Conversation not found or access denied.'
        )

    provider = get_ai_provider()

    if not callable(getattr(provider, 'generate_plan', None)):
        raise APIException(
            'This AI provider does not support plan generation yet.'
        )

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

    result = provider.generate_plan(messages)

    if not isinstance(result, dict):
        raise ValidationError('AI returned an invalid plan.')

    title = result.get('title')
    description = result.get('description', '')
    actions = result.get('actions')

    if not isinstance(title, str) or not title.strip():
        raise ValidationError('AI plan title is invalid.')

    if not isinstance(description, str):
        raise ValidationError('AI plan description is invalid.')

    prepared_plan = prepare_ai_plan(
        user=user,
        title=title,
        description=description,
        actions=actions,
    )

    return create_ai_plan(
        user=user,
        conversation_id=conversation_id,
        **prepared_plan,
    )


@transaction.atomic
def update_ai_plan_status(*, user, plan_id, new_status):
    plan = get_plan_by_id(
        user=user,
        plan_id=plan_id,
    )

    if plan is None:
        raise PermissionDenied(
            'Plan not found or access denied.'
        )

    allowed_statuses = {
        AIPlan.Status.APPROVED,
        AIPlan.Status.REJECTED,
    }

    if new_status not in allowed_statuses:
        raise ValidationError('Invalid plan status.')

    if plan.status != AIPlan.Status.PENDING:
        raise ValidationError(
            'This plan has already been reviewed.'
        )

    plan.status = new_status
    plan.save(update_fields=['status', 'updated_at'])

    return plan


@transaction.atomic
def execute_ai_plan(*, user, plan_id):
    plan = (
        AIPlan.objects
        .select_for_update()
        .filter(created_by=user, id=plan_id)
        .first()
    )

    if plan is None:
        raise PermissionDenied(
            'Plan not found or access denied.'
        )

    if plan.status != AIPlan.Status.APPROVED:
        raise ValidationError(
            'Only approved plans can be executed.'
        )

    if not isinstance(plan.actions, list) or not plan.actions:
        raise ValidationError('Plan has no valid actions.')

    for action in plan.actions:
        if not isinstance(action, dict):
            raise ValidationError('Invalid action format.')

        result = execute_action(
            user=user,
            action=action,
        )

        AIActionLog.objects.create(
            plan=plan,
            action_type=action['action_type'],
            input_data=action,
            output_data={
                'id': result.id,
                'label': (
                    getattr(result, 'title', None)
                    or getattr(result, 'name', '')
                ),
            },
            status=AIActionLog.Status.SUCCESS,
        )

    plan.status = AIPlan.Status.EXECUTED
    plan.save(update_fields=['status', 'updated_at'])

    return plan
