from .selectors import (
    get_task_statistics,
    get_project_statistics,
)


def get_analytics_overview(user, workspace_id=None):
    task_stats = get_task_statistics(user, workspace_id)
    project_stats = get_project_statistics(
        user,
        workspace_id
    )

    total_tasks = task_stats['total']
    completed_tasks = task_stats['completed']

    completion_rate = (
        round(completed_tasks / total_tasks * 100, 2)
        if total_tasks > 0 else 0
    )

    return {
        'tasks': task_stats,
        'projects': project_stats,
        'completion_rate': completion_rate,
    }
