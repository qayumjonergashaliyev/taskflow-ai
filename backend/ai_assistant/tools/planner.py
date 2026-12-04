
from rest_framework.exceptions import ValidationError

from .registry import get_tool


SUPPORTED_ACTIONS = {
    'create_project',
    'create_task',
}


def prepare_ai_action(*, user, action_data):
    if not isinstance(action_data, dict):
        raise ValidationError('Invalid action format.')

    action_type = action_data.get('action_type')

    if action_type not in SUPPORTED_ACTIONS:
        raise ValidationError('Unsupported AI action.')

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

    prepared_actions = []

    for action in actions:
        prepared_actions.append(
            prepare_ai_action(
                user=user,
                action_data=action,
            )
        )

    return {
        'title': title,
        'description': description,
        'actions': prepared_actions,
    }
