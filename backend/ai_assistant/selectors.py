from .models import (
    AIConversation,
    AIMessage,
    AIPlan,
    AIUsage,
    AIActionLog,
)


def get_user_conversations(user):
    return AIConversation.objects.filter(user=user)


def get_conversation_by_id(*, user, conversation_id):
    return AIConversation.objects.filter(
        user=user
    ).filter(
        id=conversation_id
    ).first()


def get_conversation_messages(*, user, conversation):
    return AIMessage.objects.filter(
        conversation__user=user,
        conversation=conversation
    )


def get_user_plans(user):
    return AIPlan.objects.filter(created_by=user)


def get_plan_by_id(*, user, plan_id):
    return AIPlan.objects.filter(
        created_by=user,
        id=plan_id
    ).first()


def get_user_ai_usage(user):
    return AIUsage.objects.filter(user=user)


def get_user_action_logs(user):
    return AIActionLog.objects.filter(
        plan__created_by=user
    ).select_related('plan')


def get_plan_action_logs(*, user, plan_id):
    return AIActionLog.objects.filter(
        plan__created_by=user,
        plan_id=plan_id,
    ).select_related('plan')

