from django.db import transaction
from rest_framework.exceptions import PermissionDenied, ValidationError

from .models import AIConversation, AIMessage, AIPlan
from .selectors import get_conversation_by_id, get_plan_by_id


@transaction.atomic
def create_conversation(*, user, title='New conversation'):
    return AIConversation.objects.create(
        user=user,
        title=title
    )


@transaction.atomic
def create_message(*, user, conversation_id, role, content):
    conversation = get_conversation_by_id(
        user=user,
        conversation_id=conversation_id
    )

    if conversation is None:
        raise PermissionDenied('Conversation not found or access denied.')

    if role not in [AIMessage.Role.USER, AIMessage.Role.ASSISTANT]:
        raise ValidationError('Invalid message role.')

    if not content or not content.strip():
        raise ValidationError('Message content cannot be empty.')

    message = AIMessage.objects.create(
        conversation=conversation,
        role=role,
        content=content.strip()
    )

    return message


@transaction.atomic
def create_ai_plan(*, user, conversation_id, title, description='', actions=None):
    conversation = get_conversation_by_id(
        user=user,
        conversation_id=conversation_id
    )

    if conversation is None:
        raise PermissionDenied('Conversation not found or access denied.')

    if not title or not title.strip():
        raise ValidationError('Plan title cannot be empty.')

    if not isinstance(actions, list):
        raise ValidationError('Actions must be a list.')

    return AIPlan.objects.create(
        conversation=conversation,
        created_by=user,
        title=title.strip(),
        description=description,
        actions=actions
    )


@transaction.atomic
def update_ai_plan_status(*, user, plan_id, new_status):
    plan = get_plan_by_id(
        user=user,
        plan_id=plan_id
    )

    if plan is None:
        raise PermissionDenied('Plan not found or access denied.')

    allowed_statuses = {
        AIPlan.Status.APPROVED: [AIPlan.Status.PENDING],
        AIPlan.Status.REJECTED: [AIPlan.Status.PENDING],
        AIPlan.Status.EXECUTED: [AIPlan.Status.APPROVED],
    }

    if new_status not in allowed_statuses:
        raise ValidationError('Invalid plan status.')

    if plan.status != AIPlan.Status.PENDING and new_status in [
        AIPlan.Status.APPROVED,
        AIPlan.Status.REJECTED
    ]:
        raise ValidationError('This plan has already been reviewed.')

    if new_status == AIPlan.Status.EXECUTED and plan.status != AIPlan.Status.APPROVED:
        raise ValidationError('Only approved plans can be executed.')

    plan.status = new_status
    plan.save(update_fields=['status', 'updated_at'])

    return plan
