
import threading

from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import close_old_connections
from django.test import TransactionTestCase
from rest_framework.exceptions import ValidationError

from ai_assistant.models import AIConversation, AIPlan, AIActionLog
from ai_assistant.services import (
    execute_ai_plan,
    update_ai_plan_status,
)
import ai_assistant.services as ai_services

from workspaces.models import Workspace, WorkspaceMembership
from projects.models import Project


User = get_user_model()


class AIPlanConcurrencyTests(TransactionTestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username='concurrent_owner',
            email='concurrent@example.com',
            password='test-password-123',
        )

        self.workspace = Workspace.objects.create(
            name='Concurrency Workspace',
            owner=self.owner,
        )

        WorkspaceMembership.objects.create(
            workspace=self.workspace,
            user=self.owner,
            role='ADMIN',
        )

        self.conversation = AIConversation.objects.create(
            user=self.owner,
            title='Concurrency test',
        )

        self.plan = AIPlan.objects.create(
            conversation=self.conversation,
            created_by=self.owner,
            title='Concurrent project creation',
            actions=[
                {
                    'action_type': 'create_project',
                    'workspace_id': self.workspace.id,
                    'name': 'Concurrent Project',
                    'description': 'Concurrency test project',
                }
            ],
        )

        update_ai_plan_status(
            user=self.owner,
            plan_id=self.plan.id,
            new_status=AIPlan.Status.APPROVED,
        )

    def test_same_plan_cannot_execute_concurrently(self):
        first_action_started = threading.Event()
        second_thread_started = threading.Event()
        release_first_action = threading.Event()

        outcomes = []

        real_execute_action = ai_services.execute_action

        def blocking_execute_action(*, user, action):
            # Birinchi thread action bajarishga kirganini bildiradi.
            first_action_started.set()

            # Birinchi transaction lockni ushlab turadi.
            if not release_first_action.wait(timeout=15):
                raise TimeoutError(
                    'Timed out waiting to release first execution.'
                )

            return real_execute_action(
                user=user,
                action=action,
            )

        def run_execution(is_second=False):
            close_old_connections()

            try:
                user = User.objects.get(pk=self.owner.pk)

                if is_second:
                    second_thread_started.set()

                result = execute_ai_plan(
                    user=user,
                    plan_id=self.plan.id,
                )

                outcomes.append(('success', result.status))

            except Exception as exc:
                outcomes.append(('error', exc))

            finally:
                close_old_connections()

        with patch(
            'ai_assistant.services.execute_action',
            side_effect=blocking_execute_action,
        ):
            first_thread = threading.Thread(
                target=run_execution,
            )

            second_thread = threading.Thread(
                target=run_execution,
                kwargs={'is_second': True},
            )

            first_thread.start()

            try:
                self.assertTrue(
                    first_action_started.wait(timeout=10),
                    'First execution did not reach execute_action.',
                )

                second_thread.start()

                self.assertTrue(
                    second_thread_started.wait(timeout=10),
                    'Second thread did not start.',
                )

            finally:
                # Birinchi transaction davom etishiga ruxsat beramiz.
                release_first_action.set()

            first_thread.join(timeout=20)
            second_thread.join(timeout=20)

        self.assertFalse(first_thread.is_alive())
        self.assertFalse(second_thread.is_alive())

        # Faqat bitta execution muvaffaqiyatli bo'lishi kerak.
        successes = [
            item for item in outcomes
            if item[0] == 'success'
        ]

        errors = [
            item for item in outcomes
            if item[0] == 'error'
        ]

        self.assertEqual(len(successes), 1)
        self.assertEqual(len(errors), 1)

        self.assertIsInstance(
            errors[0][1],
            ValidationError,
        )

        # Project faqat bir marta yaratilgan bo'lishi kerak.
        self.assertEqual(
            Project.objects.filter(
                workspace=self.workspace,
                name='Concurrent Project',
            ).count(),
            1,
        )

        # Plan EXECUTED holatiga o'tgan bo'lishi kerak.
        self.plan.refresh_from_db()

        self.assertEqual(
            self.plan.status,
            AIPlan.Status.EXECUTED,
        )

        # Bitta muvaffaqiyatli action log bo'lishi kerak.
        self.assertEqual(
            AIActionLog.objects.filter(
                plan=self.plan,
                status=AIActionLog.Status.SUCCESS,
            ).count(),
            1,
        )
