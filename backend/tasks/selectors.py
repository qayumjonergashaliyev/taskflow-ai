from django.db.models import Q

from .models import Task


def get_user_tasks(user):
    return (
        Task.objects
        .filter(
            Q(project__workspace__owner=user) |
            Q(project__workspace__memberships__user=user)
        )
        .select_related(
            'project',
            'project__workspace',
            'assigned_to',
            'created_by'
        )
        .distinct()
    )


def get_task_by_id(user, task_id):
    return get_user_tasks(user).filter(id=task_id).first()