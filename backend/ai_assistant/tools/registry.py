from .project_tools import prepare_create_project
from .task_tools import prepare_create_task


TOOL_REGISTRY = {
    'create_project': prepare_create_project,
    'create_task': prepare_create_task,
}


def get_tool(name):
    return TOOL_REGISTRY.get(name)