from django.urls import path

from .views import (
    AIConversationListCreateView,
    AIConversationMessageView,
    AIPlanListView,
    AIPlanActionView,
    AIGeneratePlanView,
    AIActionLogListView,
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
        'conversations/<int:conversation_id>/generate-plan/',
        AIGeneratePlanView.as_view(),
        name='ai-generate-plan'
    ),
    path(
        'plans/',
        AIPlanListView.as_view(),
        name='ai-plans'
    ),
    # Muhim: bu route umumiy action route'dan oldin turadi.
    path(
        'plans/<int:plan_id>/action-logs/',
        AIActionLogListView.as_view(),
        name='ai-plan-action-logs'
    ),
    path(
        'action-logs/',
        AIActionLogListView.as_view(),
        name='ai-action-logs'
    ),
    path(
        'plans/<int:plan_id>/<str:action>/',
        AIPlanActionView.as_view(),
        name='ai-plan-action'
    ),
]
