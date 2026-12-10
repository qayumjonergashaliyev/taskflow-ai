from django.db.models import Q

from .models import Attachment


def get_user_attachments(user):
    return Attachment.objects.filter(
        Q(task__project__workspace__memberships__user=user)
        | Q(task__project__workspace__owner=user)
    ).select_related(
        'task',
        'uploaded_by',
        'task__project',
        'task__project__workspace',
    ).distinct()
