from django.urls import path
from .views import WorkspaceListCreateView, WorkspaceMembersView

urlpatterns = [
    path('', WorkspaceListCreateView.as_view(), name='workspace-list-create'),
    path(
        '<int:workspace_id>/members/',
        WorkspaceMembersView.as_view()
    ),
]