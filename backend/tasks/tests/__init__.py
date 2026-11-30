
from notifications.models import Notification


def test_assigned_user_receives_notification(self):
    from notifications.models import Notification

    self.client.force_authenticate(user=self.owner)

    response = self.client.post(
        '/api/v1/tasks/',
        {
            'project': self.project.id,
            'title': 'Notification integration test',
            'description': 'Testing task assignment',
            'assigned_to': self.member.id,
            'priority': 'HIGH',
            'status': 'TODO',
        },
        format='json'
    )

    self.assertEqual(response.status_code, 201)

    self.assertTrue(
        Notification.objects.filter(
            recipient=self.member,
            notification_type=Notification.Type.TASK_ASSIGNED,
            related_task_id=response.data['id']
        ).exists()
    )
