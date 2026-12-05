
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
    if (
        isinstance(project_id, bool)
        or not isinstance(project_id, (int, str))
        or not str(project_id).isdigit()
        or int(project_id) <= 0
    ):
        raise ValidationError({
            'project_id': 'Invalid project ID.'
        })

    project_id = int(project_id)

    if not isinstance(title, str) or not title.strip():
        raise ValidationError({
            'title': 'Task title is required.'
        })

    if len(title.strip()) > Task._meta.get_field('title').max_length:
        raise ValidationError({
            'title': 'Task title is too long.'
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
