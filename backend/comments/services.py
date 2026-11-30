from rest_framework.exceptions import PermissionDenied

from .models import Comment
from tasks.models import Task
from workspaces.models import WorkspaceMembership
from notifications.services import create_notification
from notifications.models import Notification


def ensure_task_membership(user, task):
    is_member = WorkspaceMembership.objects.filter(
        workspace=task.project.workspace,
        user=user
    ).exists()

    if not is_member:
        raise PermissionDenied(
            'You are not a member of this workspace.'
        )


def create_comment(*, user, task_id, content):
    task = Task.objects.select_related(
        'project__workspace',
        'created_by'
    ).filter(id=task_id).first()

    if task is None:
        from rest_framework.exceptions import NotFound
        raise NotFound('Task not found.')

    ensure_task_membership(user, task)

    comment = Comment.objects.create(
        task=task,
        author=user,
        content=content
    )

    if task.created_by_id != user.id:
        create_notification(
            recipient=task.created_by,
            notification_type=Notification.Type.COMMENT_ADDED,
            title='New comment on your task',
            message=(
                f'{user.username} commented on your task: '
                f'{task.title}'
            ),
            related_task=task
        )

    return comment

def update_comment(*, comment, user, content):
    if comment.author_id != user.id:
        raise PermissionDenied(
            'Only the comment author can edit this comment.'
        )

    comment.content = content
    comment.save(update_fields=['content', 'updated_at'])

    return comment


def delete_comment(*, comment, user):
    is_admin = (
        comment.task.project.workspace.owner_id == user.id
        or WorkspaceMembership.objects.filter(
            workspace=comment.task.project.workspace,
            user=user,
            role='ADMIN'
        ).exists()
    )

    if comment.author_id != user.id and not is_admin:
        raise PermissionDenied(
            'You do not have permission to delete this comment.'
        )

    comment.delete()