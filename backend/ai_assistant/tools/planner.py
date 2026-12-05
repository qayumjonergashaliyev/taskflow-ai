
from rest_framework.exceptions import ValidationError

from .registry import get_tool


SUPPORTED_ACTIONS = {
    'create_project',
    'create_task',
}

MAX_ACTIONS_PER_PLAN = 10

ACTION_REQUIRED_FIELDS = {
    'create_project': {
        'action_type',
        'workspace_id',
        'name',
        'description',
    },
    'create_task': {
        'action_type',
        'project_id',
        'title',
        'description',
        'priority',
    },
}


def prepare_ai_action(*, user, action_data):
    if not isinstance(action_data, dict):
        raise ValidationError('Invalid action format.')

    action_type = action_data.get('action_type')

    if action_type not in SUPPORTED_ACTIONS:
        raise ValidationError('Unsupported AI action.')

    required_fields = ACTION_REQUIRED_FIELDS[action_type]

    unknown_fields = set(action_data) - required_fields

    if unknown_fields:
        raise ValidationError(
            'Action contains unsupported fields.'
        )

    missing_fields = required_fields - set(action_data)

    if missing_fields:
        raise ValidationError(
            'Action is missing required fields.'
        )

    tool = get_tool(action_type)

    if tool is None:
        raise ValidationError('Tool not found.')

    parameters = {
        key: value
        for key, value in action_data.items()
        if key != 'action_type'
    }

    return tool(user=user, **parameters)


def prepare_ai_plan(*, user, title, description, actions):
    if not isinstance(actions, list) or not actions:
        raise ValidationError('At least one action is required.')

    if len(actions) > MAX_ACTIONS_PER_PLAN:
        raise ValidationError(
            'A plan cannot contain more than 10 actions.'
        )

    if not isinstance(title, str) or not title.strip():
        raise ValidationError('Plan title is required.')

    if len(title) > 200:
        raise ValidationError('Plan title is too long.')

    if not isinstance(description, str):
        raise ValidationError('Invalid plan description.')

    prepared_actions = []

    for action in actions:
        prepared_actions.append(
            prepare_ai_action(
                user=user,
                action_data=action,
            )
        )

    return {
        'title': title.strip(),
        'description': description.strip(),
        'actions': prepared_actions,
    }
