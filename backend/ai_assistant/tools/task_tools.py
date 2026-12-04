from django.db.models import Q
from rest_framework.exceptions import ValidationError

from projects.models import Project
from tasks.models import Task


def prepare_create_task(
    *,
    user,
    project_id,
    title,
    description='',
    priority=Task.Priority.MEDIUM,
):
    if not isinstance(title, str) or not title.strip():
        raise ValidationError({
            'title': 'Task title is required.'
        })

    if len(title.strip()) > 255:
        raise ValidationError({
            'title': 'Task title cannot exceed 255 characters.'
        })

    if not isinstance(description, str):
        raise ValidationError({
            'description': 'Description must be a string.'
        })

    if not isinstance(priority, str):
        raise ValidationError({
            'priority': 'Priority must be a string.'
        })

    if priority not in Task.Priority.values:
        raise ValidationError({
            'priority': 'Invalid task priority.'
        })

    try:
        project_id = int(project_id)
    except (TypeError, ValueError):
        raise ValidationError({
            'project_id': 'Invalid project ID.'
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
