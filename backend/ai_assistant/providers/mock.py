
import re


class MockAIProvider:

    def generate_reply(self, messages):
        if not messages:
            return "Hello! I am TaskFlow AI."

        last_message = messages[-1]['content'].lower()

        if 'plan' in last_message or 'reja' in last_message:
            answer = (
                "TaskFlow AI development plan:\n"
                "1. Define project requirements.\n"
                "2. Build authentication and workspaces.\n"
                "3. Implement projects and tasks.\n"
                "4. Add Kanban board.\n"
                "5. Integrate AI assistant.\n"
                "6. Add analytics and notifications.\n"
                "7. Test and deploy the application."
            )
        elif 'task' in last_message or 'vazifa' in last_message:
            answer = (
                "I can help organize your tasks. "
                "Divide them into TODO, IN_PROGRESS, "
                "REVIEW and DONE statuses."
            )
        else:
            answer = (
                "Hello! I am TaskFlow AI. "
                "I can help you organize projects, "
                "tasks and development workflows."
            )

        return answer

    def generate_plan(self, messages):
        import re

        user_messages = [
            message
            for message in messages
            if message.get('role') == 'user'
        ]

        if not user_messages:
            return {
                'title': 'Empty Plan',
                'description': 'No user request provided.',
                'actions': [],
            }

        prompt = user_messages[-1]['content'].strip()

        match = re.search(
            r'\b(?:called|named)\s+(.+?)\s+in\s+workspace\s+#?(\d+)\b',
            prompt,
            re.IGNORECASE,
        )

        if (
            match
            and any(
                word in prompt.lower()
                for word in ['project', 'loyiha']
            )
        ):
            project_name = match.group(1).strip().strip('"\'')
            workspace_id = int(match.group(2))

            return {
                'title': f'Create {project_name}',
                'description': 'AI-generated project creation plan.',
                'actions': [
                    {
                        'action_type': 'create_project',
                        'workspace_id': workspace_id,
                        'name': project_name,
                        'description': '',
                    }
                ],
            }

        return {
            'title': 'TaskFlow AI Plan',
            'description': (
                'Please specify a project name and workspace ID.'
            ),
            'actions': [],
        }