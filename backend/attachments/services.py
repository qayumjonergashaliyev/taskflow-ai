from pathlib import Path

from rest_framework.exceptions import PermissionDenied, NotFound

from .models import Attachment
from tasks.models import Task
from workspaces.models import WorkspaceMembership


MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    '.pdf',
    '.png',
    '.jpg',
    '.jpeg',
    '.webp',
    '.txt',
    '.docx',
}


def create_attachment(*, user, task_id, uploaded_file):
    task = Task.objects.select_related(
        'project__workspace'
    ).filter(id=task_id).first()

    if task is None:
        raise NotFound('Task not found.')

    is_member = WorkspaceMembership.objects.filter(
        workspace=task.project.workspace,
        user=user
    ).exists()

    if not is_member:
        raise PermissionDenied(
            'You are not a member of this workspace.'
        )

    extension = Path(uploaded_file.name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        from rest_framework.exceptions import ValidationError
        raise ValidationError(
            'This file format is not allowed.'
        )

    if uploaded_file.size > MAX_FILE_SIZE:
        from rest_framework.exceptions import ValidationError
        raise ValidationError(
            'File size cannot exceed 10 MB.'
        )

    return Attachment.objects.create(
        task=task,
        uploaded_by=user,
        file=uploaded_file,
        original_name=Path(uploaded_file.name).name,
        file_size=uploaded_file.size,
    )


def delete_attachment(*, attachment, user):
    workspace = attachment.task.project.workspace

    is_admin = (
        workspace.owner_id == user.id
        or WorkspaceMembership.objects.filter(
            workspace=workspace,
            user=user,
            role='ADMIN'
        ).exists()
    )

    if attachment.uploaded_by_id != user.id and not is_admin:
        raise PermissionDenied(
            'You cannot delete this attachment.'
        )

    attachment.delete()