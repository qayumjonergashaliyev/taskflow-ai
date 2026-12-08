from django.test import SimpleTestCase

from ai_assistant.providers.mock import MockAIProvider


class MockAIProviderTests(SimpleTestCase):

    def setUp(self):
        self.provider = MockAIProvider()

    # GENERATE REPLY TESTS

    def test_generate_reply_with_empty_messages(self):
        result = self.provider.generate_reply([])

        self.assertEqual(
            result,
            "Hello! I am TaskFlow AI."
        )

    def test_generate_reply_with_plan_keyword(self):
        result = self.provider.generate_reply([
            {'role': 'user', 'content': 'Give me a plan'}
        ])

        self.assertIn('development plan', result)
        self.assertIn('Define project requirements', result)

    def test_generate_reply_with_reja_keyword(self):
        result = self.provider.generate_reply([
            {'role': 'user', 'content': 'Menga reja kerak'}
        ])

        self.assertIn('development plan', result)

    def test_generate_reply_with_task_keyword(self):
        result = self.provider.generate_reply([
            {'role': 'user', 'content': 'Help me with a task'}
        ])

        self.assertIn('TODO', result)
        self.assertIn('DONE', result)

    def test_generate_reply_with_vazifa_keyword(self):
        result = self.provider.generate_reply([
            {'role': 'user', 'content': 'Menga vazifa kerak'}
        ])

        self.assertIn('organize your tasks', result)

    def test_generate_reply_with_general_message(self):
        result = self.provider.generate_reply([
            {'role': 'user', 'content': 'Hello'}
        ])

        self.assertIn('TaskFlow AI', result)
        self.assertIn('projects', result)

    def test_generate_reply_uses_last_message(self):
        result = self.provider.generate_reply([
            {'role': 'user', 'content': 'Hello'},
            {'role': 'user', 'content': 'Create a task'}
        ])

        self.assertIn('TODO', result)

    # GENERATE PLAN TESTS

    def test_generate_plan_without_user_messages(self):
        result = self.provider.generate_plan([
            {'role': 'assistant', 'content': 'Hello'}
        ])

        self.assertEqual(result['title'], 'Empty Plan')
        self.assertEqual(result['actions'], [])

    def test_generate_plan_with_empty_messages(self):
        result = self.provider.generate_plan([])

        self.assertEqual(result['title'], 'Empty Plan')
        self.assertEqual(result['actions'], [])

    def test_generate_task_with_default_priority(self):
        result = self.provider.generate_plan([
            {
                'role': 'user',
                'content': 'Create a task called Test API in project 5'
            }
        ])

        action = result['actions'][0]

        self.assertEqual(action['action_type'], 'create_task')
        self.assertEqual(action['project_id'], 5)
        self.assertEqual(action['title'], 'Test API')
        self.assertEqual(action['priority'], 'MEDIUM')

    def test_generate_task_with_custom_priority(self):
        result = self.provider.generate_plan([
            {
                'role': 'user',
                'content': (
                    'Create a task called Fix login '
                    'in project 3 with high priority'
                )
            }
        ])

        action = result['actions'][0]

        self.assertEqual(action['priority'], 'HIGH')

    def test_generate_task_with_quoted_title(self):
        result = self.provider.generate_plan([
            {
                'role': 'user',
                'content': (
                    'Create a task called "Fix login bug" '
                    'in project #12'
                )
            }
        ])

        self.assertEqual(
            result['actions'][0]['title'],
            'Fix login bug'
        )

    def test_generate_project(self):
        result = self.provider.generate_plan([
            {
                'role': 'user',
                'content': 'Create project called Website in workspace 7'
            }
        ])

        action = result['actions'][0]

        self.assertEqual(action['action_type'], 'create_project')
        self.assertEqual(action['workspace_id'], 7)
        self.assertEqual(action['name'], 'Website')

    def test_generate_project_with_named_keyword(self):
        result = self.provider.generate_plan([
            {
                'role': 'user',
                'content': 'Create project named Backend in workspace #4'
            }
        ])

        self.assertEqual(
            result['actions'][0]['name'],
            'Backend'
        )

    def test_generate_plan_with_unsupported_request(self):
        result = self.provider.generate_plan([
            {
                'role': 'user',
                'content': 'Tell me something interesting'
            }
        ])

        self.assertEqual(result['title'], 'TaskFlow AI Plan')
        self.assertEqual(result['actions'], [])

    def test_generate_plan_uses_last_user_message(self):
        result = self.provider.generate_plan([
            {
                'role': 'user',
                'content': 'Create a task called Old task in project 1'
            },
            {
                'role': 'assistant',
                'content': 'Okay'
            },
            {
                'role': 'user',
                'content': 'Create a task called New task in project 2'
            }
        ])

        self.assertEqual(
            result['actions'][0]['title'],
            'New task'
        )
        self.assertEqual(
            result['actions'][0]['project_id'],
            2
        )