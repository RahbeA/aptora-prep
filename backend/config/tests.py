from django.test import TestCase, override_settings


class MaintenanceTests(TestCase):
    def test_off_by_default(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 200)
        self.assertEqual(self.client.get("/api/status/").json()["maintenance"], False)

    @override_settings(
        MAINTENANCE_MODE=True,
        MAINTENANCE_UNTIL="6:00 AM ET",
        STORAGES={
            "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
            "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
        },
    )
    def test_on(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 503)
        self.assertEqual(self.client.get("/login").status_code, 503)
        self.assertEqual(self.client.get("/healthz").status_code, 200)
        self.assertEqual(self.client.get("/admin/login/").status_code, 200)
        self.assertEqual(self.client.get("/api/status/").json()["until"], "6:00 AM ET")
