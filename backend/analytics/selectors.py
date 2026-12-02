from django.db.models import Count, Q

from tasks.models import Task
from projects.models import Project
from workspaces.models import WorkspaceMembership


def get_user_workspace_ids(user):
    return WorkspaceMembership.objects.filter(
        user=user
    ).values_list('workspace_id', flat=True)


def get_workspace_tasks(user, workspace_id=None):
    workspace_ids = get_user_workspace_ids(user)

    queryset = Task.objects.filter(
        project__workspace_id__in=workspace_ids
    )

    if workspace_id is not None:
        queryset = queryset.filter(
            project__workspace_id=workspace_id
        )

    return queryset


def get_task_statistics(user, workspace_id=None):
    tasks = get_workspace_tasks(user, workspace_id)

    return tasks.aggregate(
        total=Count('id'),
        todo=Count('id', filter=Q(status='TODO')),
        in_progress=Count(
            'id',
            filter=Q(status='IN_PROGRESS')
        ),
        review=Count('id', filter=Q(status='REVIEW')),
        completed=Count('id', filter=Q(status='DONE')),
    )


def get_project_statistics(user, workspace_id=None):
    workspace_ids = get_user_workspace_ids(user)

    projects = Project.objects.filter(
        workspace_id__in=workspace_ids
    )

    if workspace_id is not None:
        projects = projects.filter(
            workspace_id=workspace_id
        )

    return projects.aggregate(
        total=Count('id'),
        active=Count('id', filter=Q(status='ACTIVE')),
        completed=Count(
            'id',
            filter=Q(status='COMPLETED')
        ),
        archived=Count(
            'id',
            filter=Q(status='ARCHIVED')
        ),
    )
