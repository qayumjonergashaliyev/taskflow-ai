from django.urls import path

from .views import (
    AIConversationListCreateView,
    AIConversationMessageView,
    AIPlanListView,
    AIPlanActionView,
    AIGeneratePlanView,
)

urlpatterns = [
    path(
        'conversations/',
        AIConversationListCreateView.as_view(),
        name='ai-conversations'
    ),
    path(
        'conversations/<int:conversation_id>/messages/',
        AIConversationMessageView.as_view(),
        name='ai-conversation-messages'
    ),
    path(
        'plans/',
        AIPlanListView.as_view(),
        name='ai-plans'
    ),
    path(
        'plans/<int:plan_id>/<str:action>/',
        AIPlanActionView.as_view(),
        name='ai-plan-action'
    ),
    path(
        'conversations/<int:conversation_id>/generate-plan/',
        AIGeneratePlanView.as_view(),
        name='ai-generate-plan'
    ),
]
