from django.core import mail
from django.test import TestCase, override_settings

from .models import ContactMessage


class ContactTests(TestCase):
    def post(self, **data):
        return self.client.post("/api/contact/", data, content_type="application/json")

    @override_settings(CONTACT_NOTIFY_EMAIL="team@example.com")
    def test_saves_and_notifies(self):
        r = self.post(name="Sam", email="sam@example.com", topic="Parent accounts", message="How do invites work?")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(ContactMessage.objects.get().topic, "Parent accounts")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("sam@example.com", mail.outbox[0].body)

    def test_validates(self):
        r = self.post(name="", email="nope", topic="Something else", message="")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(set(r.json()), {"name", "email", "topic", "message"})
        self.assertFalse(ContactMessage.objects.exists())

    def test_requires_csrf(self):
        from django.test import Client

        c = Client(enforce_csrf_checks=True)
        r = c.post("/api/contact/", {"name": "Sam", "email": "s@example.com", "message": "Hi"}, content_type="application/json")
        self.assertEqual(r.status_code, 403)
