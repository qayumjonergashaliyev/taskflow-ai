from rest_framework.exceptions import ValidationError
from projects.services import create_project
from tasks.services import create_task
from projects.models import Project



def execute_create_project(*, user, action):
    return create_project(
        user=user,
        workspace_id=action['workspace_id'],
        name=action['name'],
        description=action.get('description', ''),
    )


def execute_create_task(*, user, action):
    project = Project.objects.filter(
        id=action['project_id']
    ).first()

    if project is None:
        raise ValidationError('Project not found.')

    task = create_task(
        user=user,
        validated_data={
            'project': project,
            'title': action['title'],
            'description': action.get('description', ''),
            'priority': action.get('priority', 'MEDIUM'),
        },
    )

    return task


EXECUTOR_REGISTRY = {
    'create_project': execute_create_project,
    'create_task': execute_create_task,
}


def execute_action(*, user, action):
    if not isinstance(action, dict):
        raise ValidationError('Invalid action format.')

    action_type = action.get('action_type')

    executor = EXECUTOR_REGISTRY.get(action_type)

    if executor is None:
        raise ValidationError('Unsupported AI action.')

    return executor(user=user, action=action)

