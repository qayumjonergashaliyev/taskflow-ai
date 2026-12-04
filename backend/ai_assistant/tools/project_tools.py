from rest_framework.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from projects.models import Project
from tasks.models import Task

from workspaces.models import Workspace


def prepare_create_project(*, user, workspace_id, name, description=''):
    if not name or not name.strip():
        raise ValidationError({
            'name': 'Project name is required.'
        })

    workspace = Workspace.objects.filter(
        id=workspace_id
    ).filter(
        models.Q(owner=user) |
        models.Q(memberships__user=user)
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

def prepare_create_task(
    *,
    user,
    project_id,
    title,
    description='',
    priority=Task.Priority.MEDIUM,
):
    if not title or not title.strip():
        raise ValidationError({
            'title': 'Task title is required.'
        })

    if priority not in Task.Priority.values:
        raise ValidationError({
            'priority': 'Invalid task priority.'
        })

    project = (
        Project.objects
        .filter(id=project_id)
        .filter(
            Q(workspace__owner=user) |
            Q(workspace__memberships__user=user)
        )
        .distinct()
        .first()
    )

    if project is None:
        raise ValidationError({
            'project_id': 'Project not found or access denied.'
        })

    return {
        'action_type': 'create_task',
        'project_id': project.id,
        'title': title.strip(),
        'description': description.strip(),
        'priority': priority,
    }
