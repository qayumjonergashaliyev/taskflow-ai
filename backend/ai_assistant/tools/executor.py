
from rest_framework.exceptions import ValidationError

from projects.models import Project
from projects.services import create_project
from tasks.models import Task
from tasks.services import create_task
from workspaces.models import Workspace


def validate_positive_id(value, field_name):
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or value <= 0
    ):
        raise ValidationError({
            field_name: 'A valid positive integer is required.'
        })


def validate_string(
    value,
    field_name,
    max_length=None,
    allow_empty=False,
):
    if not isinstance(value, str):
        raise ValidationError({
            field_name: 'A valid string is required.'
        })

    value = value.strip()

    if not value and not allow_empty:
        raise ValidationError({
            field_name: 'This field cannot be empty.'
        })

    if max_length is not None and len(value) > max_length:
        raise ValidationError({
            field_name: f'Maximum length is {max_length} characters.'
        })

    return value


def validate_action_fields(
    action,
    required_fields,
    optional_fields,
):
    allowed_fields = set(required_fields) | set(optional_fields)

    missing_fields = set(required_fields) - set(action.keys())
    unknown_fields = set(action.keys()) - allowed_fields

    if missing_fields:
        raise ValidationError({
            'missing_fields': sorted(missing_fields)
        })

    if unknown_fields:
        raise ValidationError({
            'unknown_fields': sorted(unknown_fields)
        })


def execute_create_project(*, user, action):
    validate_action_fields(
        action,
        required_fields={
            'action_type',
            'workspace_id',
            'name',
        },
        optional_fields={'description'},
    )

    validate_positive_id(
        action['workspace_id'],
        'workspace_id',
    )

    name = validate_string(
        action['name'],
        'name',
        max_length=150,
    )

    description = validate_string(
        action.get('description', ''),
        'description',
        max_length=5000,
        allow_empty=True,
    )

    return create_project(
        user=user,
        workspace_id=action['workspace_id'],
        name=name,
        description=description,
    )


def execute_create_task(*, user, action):
    validate_action_fields(
        action,
        required_fields={
            'action_type',
            'project_id',
            'title',
        },
        optional_fields={
            'description',
            'priority',
        },
    )

    validate_positive_id(
        action['project_id'],
        'project_id',
    )

    title = validate_string(
        action['title'],
        'title',
        max_length=255,
    )

    description = validate_string(
        action.get('description', ''),
        'description',
        max_length=5000,
        allow_empty=True,
    )

    priority = action.get(
        'priority',
        Task.Priority.MEDIUM,
    )

    if not isinstance(priority, str):
        raise ValidationError({
            'priority': 'Invalid task priority.'
        })

    allowed_priorities = {
        choice[0] for choice in Task.Priority.choices
    }

    if priority not in allowed_priorities:
        raise ValidationError({
            'priority': 'Invalid task priority.'
        })

    project = Project.objects.filter(
        id=action['project_id'],
        workspace__in=Workspace.objects.filter(
            owner=user
        ) | Workspace.objects.filter(
            memberships__user=user
        ),
    ).distinct().first()

    if project is None:
        raise ValidationError(
            'Project not found or access denied.'
        )

    return create_task(
        user=user,
        validated_data={
            'project': project,
            'title': title,
            'description': description,
            'priority': priority,
        },
    )


EXECUTOR_REGISTRY = {
    'create_project': execute_create_project,
    'create_task': execute_create_task,
}


def execute_action(*, user, action):
    if not isinstance(action, dict):
        raise ValidationError('Invalid action format.')

    action_type = action.get('action_type')

    if (
        not isinstance(action_type, str)
        or not action_type.strip()
        or action_type != action_type.strip()
    ):
        raise ValidationError('Invalid action type.')

    executor = EXECUTOR_REGISTRY.get(action_type)

    if executor is None:
        raise ValidationError('Unsupported AI action.')

    return executor(
        user=user,
        action=action,
    )
