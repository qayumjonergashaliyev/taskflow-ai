from django.test import TestCase
from users.serializers import RegisterSerializer
from django.contrib.auth import get_user_model

import importlib
import config.urls as project_urls
from django.test import override_settings

User = get_user_model()


class RegisterSerializerTests(TestCase):

    def test_create_user_successfully(self):
        data = {
            'username': 'testdeveloper',
            'email': 'testdeveloper@example.com',
            'password': 'StrongPassword123!'
        }

        serializer = RegisterSerializer(data=data)

        self.assertTrue(serializer.is_valid(), serializer.errors)

        user = serializer.save()

        self.assertIsInstance(user, User)
        self.assertEqual(user.username, 'testdeveloper')
        self.assertEqual(user.email, 'testdeveloper@example.com')
        self.assertTrue(user.check_password('StrongPassword123!'))

class URLConfigTests(TestCase):

    def test_media_urls_added_when_debug_enabled(self):
        try:
            with override_settings(
                DEBUG=True,
                MEDIA_URL='/media/',
                MEDIA_ROOT='/tmp/test-media'
            ):
                urls = importlib.reload(project_urls)

                self.assertTrue(
                    any(
                        'media' in str(pattern.pattern)
                        for pattern in urls.urlpatterns
                    )
                )
        finally:
            importlib.reload(project_urls)