from django.db import transaction
from rest_framework import status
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
import hashlib
import json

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
    plan = AIPlan.objects.select_for_update().filter(
        created_by=user,
        id=plan_id,
    ).first()

    if plan is None:
        raise PermissionDenied(
            'Plan not found or access denied.'
        )

    if plan.status != AIPlan.Status.PENDING:
        raise ValidationError(
            'Only pending plans can be updated.'
        )

    if new_status == AIPlan.Status.APPROVED:
        if not isinstance(plan.actions, list) or not plan.actions:
            raise ValidationError(
                'Plan has no valid actions.'
            )

        plan.actions_hash = calculate_actions_hash(
            plan.actions
        )

    elif new_status != AIPlan.Status.REJECTED:
        raise ValidationError('Invalid plan status.')

    plan.status = new_status

    plan.save(
        update_fields=[
            'status',
            'actions_hash',
            'updated_at',
        ]
    )

    return plan


def execute_ai_plan(*, user, plan_id):
    try:
        with transaction.atomic():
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
            if not plan.actions_hash:
                raise ValidationError(
                    'Plan integrity hash is missing.'
                )

            current_hash = calculate_actions_hash(
                plan.actions
            )

            if current_hash != plan.actions_hash:
                raise ValidationError(
                    'Plan actions have been modified.'
                )

            if not isinstance(plan.actions, list) or not plan.actions:
                raise ValidationError('Plan has no valid actions.')

            results = []

            for action in plan.actions:
                if not isinstance(action, dict):
                    raise ValidationError('Invalid action format.')

                result = execute_action(
                    user=user,
                    action=action,
                )

                results.append({
                    'action_type': action['action_type'],
                    'input_data': action,
                    'output_data': {
                        'id': result.id,
                        'label': (
                            getattr(result, 'title', None)
                            or getattr(result, 'name', '')
                        ),
                    },
                })

            plan.status = AIPlan.Status.EXECUTED
            plan.save(update_fields=['status', 'updated_at'])

            for item in results:
                AIActionLog.objects.create(
                    plan=plan,
                    action_type=item['action_type'],
                    input_data=item['input_data'],
                    output_data=item['output_data'],
                    status=AIActionLog.Status.SUCCESS,
                )

            return plan

    except Exception as exc:
        # Xatolik transaction rollback bo'lgandan keyin log saqlanadi.
        if isinstance(exc, (PermissionDenied, ValidationError)):
            raise

        with transaction.atomic():
            failed_plan = AIPlan.objects.filter(
                created_by=user,
                id=plan_id,
                status=AIPlan.Status.APPROVED,
            ).first()

            if failed_plan:
                AIActionLog.objects.create(
                    plan=failed_plan,
                    action_type='PLAN_EXECUTION',
                    input_data={'plan_id': plan_id},
                    output_data={},
                    status=AIActionLog.Status.FAILED,
                    error_message=str(exc)[:2000],
                )

        raise



def calculate_actions_hash(actions):
    serialized_actions = json.dumps(
        actions,
        sort_keys=True,
        separators=(',', ':'),
        ensure_ascii=False,
    )

    return hashlib.sha256(
        serialized_actions.encode('utf-8')
    ).hexdigest()
