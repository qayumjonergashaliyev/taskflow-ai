from django.db.models import Q


def filter_tasks(queryset, params):
    project = params.get('project')
    status = params.get('status')
    priority = params.get('priority')
    assigned_to = params.get('assigned_to')
    search = params.get('search')
    ordering = params.get('ordering')

    if project:
        queryset = queryset.filter(project_id=project)

    if status:
        queryset = queryset.filter(status=status)

    if priority:
        queryset = queryset.filter(priority=priority)

    if assigned_to:
        queryset = queryset.filter(assigned_to_id=assigned_to)

    if search:
        queryset = queryset.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search)
        )

    allowed_ordering = [
        'created_at',
        '-created_at',
        'due_date',
        '-due_date',
        'priority',
        '-priority',
        'title',
        '-title',
    ]

    if ordering in allowed_ordering:
        queryset = queryset.order_by(ordering)

    return queryset