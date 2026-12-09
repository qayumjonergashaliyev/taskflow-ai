from django.test import SimpleTestCase

from attachments.models import Attachment


class AttachmentModelTests(SimpleTestCase):

    def test_attachment_string_representation(self):
        attachment = Attachment(
            original_name='report.pdf'
        )

        self.assertEqual(str(attachment), 'report.pdf')