from django.db.models import Q

from .models import Comment


def get_user_comments(user):
    return Comment.objects.filter(
        Q(task__project__workspace__memberships__user=user) |
        Q(task__project__workspace__owner=user)
    ).select_related(
        'task',
        'author',
        'task__project',
        'task__project__workspace',
    ).distinct()


def get_task_comments(user, task_id):
    return get_user_comments(user).filter(task_id=task_id)
