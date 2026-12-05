
from django.db.models import Q
from rest_framework.exceptions import ValidationError

from workspaces.models import Workspace


def prepare_create_project(*, user, workspace_id, name, description=''):
    if (
        isinstance(workspace_id, bool)
        or not isinstance(workspace_id, int)
        or workspace_id <= 0
    ):
        raise ValidationError({
            'workspace_id': 'Invalid workspace ID.'
        })

    if not isinstance(name, str) or not name.strip():
        raise ValidationError({
            'name': 'Project name is required.'
        })

    if len(name.strip()) > 150:
        raise ValidationError({
            'name': 'Project name cannot exceed 150 characters.'
        })

    if not isinstance(description, str):
        raise ValidationError({
            'description': 'Invalid project description.'
        })

    workspace = Workspace.objects.filter(
        Q(owner=user) | Q(memberships__user=user),
        id=workspace_id,
    ).distinct().first()

    if workspace is None:
        raise ValidationError({
            'workspace_id': 'Workspace not found or access denied.'
        })

    return {
        'action_type': 'create_project',
        'workspace_id': workspace.id,
        'name': name.strip(),
        'description': description.strip(),
    }
