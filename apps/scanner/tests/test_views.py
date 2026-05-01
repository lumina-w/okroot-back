from rest_framework import status
from rest_framework.test import APITestCase

from apps.scanner.models import ScanEntry
from apps.users.models import User


class ScannerViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="scan@example.com",
            name="Scan User",
            password="testpass123",
        )

    def test_create_scan_entry_authenticated(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/api/scanner/analyze/",
            {"image_base64": "dGVzdC1pbWFnZQ=="},
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["message"], "Scan analysis created.")
        self.assertEqual(response.data["data"]["product_name"], "Test Product")
        self.assertEqual(response.data["data"]["verdict"], ScanEntry.VERDICT_UNKNOWN)
        self.assertEqual(response.data["data"]["analysis_text"], "Pending AI analysis")
        self.assertEqual(ScanEntry.objects.count(), 1)
        self.assertEqual(ScanEntry.objects.first().user, self.user)

    def test_create_scan_entry_unauthenticated(self):
        response = self.client.post(
            "/api/scanner/analyze/",
            {"image_base64": "dGVzdC1pbWFnZQ=="},
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(ScanEntry.objects.count(), 0)

    def test_history_returns_user_scans(self):
        other_user = User.objects.create_user(
            email="other-scan@example.com",
            name="Other Scan User",
            password="testpass123",
        )
        older_scan = ScanEntry.objects.create(
            user=self.user,
            product_name="Older Product",
            verdict=ScanEntry.VERDICT_OK,
            analysis_text="Older analysis",
        )
        newer_scan = ScanEntry.objects.create(
            user=self.user,
            product_name="Newer Product",
            verdict=ScanEntry.VERDICT_CAUTION,
            analysis_text="Newer analysis",
        )
        ScanEntry.objects.create(
            user=other_user,
            product_name="Other Product",
            verdict=ScanEntry.VERDICT_NO,
            analysis_text="Other analysis",
        )
        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/scanner/history/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["message"], "Scan history retrieved.")
        self.assertEqual(len(response.data["data"]), 2)
        self.assertEqual(response.data["data"][0]["id"], newer_scan.id)
        self.assertEqual(response.data["data"][1]["id"], older_scan.id)
