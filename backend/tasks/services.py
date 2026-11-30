from django.db import transaction
from rest_framework.exceptions import ValidationError, PermissionDenied

from .models import Task
from workspaces.models import WorkspaceMembership
from notifications.services import notify_task_assigned


def is_workspace_member(workspace, user):
    return (
        workspace.owner_id == user.id or
        WorkspaceMembership.objects.filter(
            workspace=workspace,
            user=user
        ).exists()
    )


def validate_assignee(project, assigned_to):
    if assigned_to is None:
        return

    if not is_workspace_member(project.workspace, assigned_to):
        raise ValidationError({
            'assigned_to': 'Assignee must belong to this workspace.'
        })


@transaction.atomic
def create_task(*, user, validated_data):
    project = validated_data['project']

    if not is_workspace_member(project.workspace, user):
        raise PermissionDenied(
            'You are not a member of this workspace.'
        )

    validate_assignee(
        project,
        validated_data.get('assigned_to')
    )

    task = Task.objects.create(
        created_by=user,
        **validated_data
    )

    notify_task_assigned(
        task=task,
        assigned_by=user
    )

    return task


@transaction.atomic
def update_task(*, task, user, validated_data):
    project = validated_data.get('project', task.project)

    if not is_workspace_member(project.workspace, user):
        raise PermissionDenied('Invalid workspace access.')

    validate_assignee(
        project,
        validated_data.get('assigned_to', task.assigned_to)
    )

    old_assigned_to_id = task.assigned_to_id

    for field, value in validated_data.items():
        setattr(task, field, value)

    task.save()

    if task.assigned_to_id != old_assigned_to_id:
        notify_task_assigned(
            task=task,
            assigned_by=user
        )

    return task



STATUS_TRANSITIONS = {
    Task.Status.TODO: [
        Task.Status.IN_PROGRESS,
    ],
    Task.Status.IN_PROGRESS: [
        Task.Status.TODO,
        Task.Status.REVIEW,
    ],
    Task.Status.REVIEW: [
        Task.Status.IN_PROGRESS,
        Task.Status.DONE,
    ],
    Task.Status.DONE: [
        Task.Status.IN_PROGRESS,
    ],
}


@transaction.atomic
def change_task_status(*, task, new_status):
    if new_status not in Task.Status.values:
        raise ValidationError({
            'status': 'Invalid task status.'
        })

    if new_status == task.status:
        return task

    allowed = STATUS_TRANSITIONS.get(task.status, [])

    if new_status not in allowed:
        raise ValidationError({
            'status': (
                f'Cannot change status from {task.status} '
                f'to {new_status}.'
            )
        })

    task.status = new_status
    task.save(update_fields=['status', 'updated_at'])

    return task