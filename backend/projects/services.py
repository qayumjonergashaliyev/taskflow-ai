from django.db.models import Q
from rest_framework.exceptions import NotFound

from workspaces.models import Workspace
from .models import Project


def create_project(*, user, workspace_id, name, description=''):
    workspace = Workspace.objects.filter(
        Q(owner=user) | Q(memberships__user=user),
        id=workspace_id,
    ).distinct().first()

    if workspace is None:
        raise NotFound('Workspace not found or access denied.')

    return Project.objects.create(
        workspace=workspace,
        name=name,
        description=description,
        created_by=user,
    )