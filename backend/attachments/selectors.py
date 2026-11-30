from .models import Attachment


def get_user_attachments(user):
    return Attachment.objects.filter(
        task__project__workspace__memberships__user=user
    ).select_related(
        'task',
        'uploaded_by',
        'task__project',
    ).distinct()