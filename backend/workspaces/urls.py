from django.urls import path
from .views import (
    WorkspaceListCreateView,
    WorkspaceMembersView,
    WorkspaceMemberRoleView,
)

urlpatterns = [
    path('', WorkspaceListCreateView.as_view(), name='workspace-list-create'),
    path(
        '<int:workspace_id>/members/',
        WorkspaceMembersView.as_view()
    ),
    path(
        '<int:workspace_id>/members/<int:member_id>/role/',
        WorkspaceMemberRoleView.as_view(),
    ),
]