
def test_new_member_receives_notification(self):
    from notifications.models import Notification

    self.client.force_authenticate(user=self.owner)

    response = self.client.post(
        f'/api/v1/workspaces/{self.workspace.id}/members/',
        {'user': self.member.id},
        format='json'
    )

    self.assertEqual(response.status_code, 201)

    self.assertTrue(
        Notification.objects.filter(
            recipient=self.member,
            notification_type=Notification.Type.MEMBER_ADDED
        ).exists()
    )
