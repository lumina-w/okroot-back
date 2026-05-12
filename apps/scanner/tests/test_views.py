from io import BytesIO
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase

from apps.scanner.models import ScanEntry
from apps.users.models import User


def _png_bytes():
    buf = BytesIO()
    Image.new("RGB", (10, 10), color="white").save(buf, format="PNG")
    return buf.getvalue()


def _png_upload(name="label.png"):
    return SimpleUploadedFile(name, _png_bytes(), content_type="image/png")


PARSED_PAYLOAD = {
    "product_name": "Yogur",
    "brand": "Alpina",
    "serving_size": "100g",
    "kcal": 100,
    "protein_g": 5.0,
    "carbs_g": 12.0,
    "fat_g": 3.0,
    "fiber_g": 0.0,
    "sugar_g": 9.0,
    "ingredients": "leche, cultivos",
    "contains_gluten": False,
    "contains_lactose": True,
    "risk_level": "contains",
    "cross_contamination_warning": False,
    "triggered_conditions": ["lactose"],
    "hidden_ingredients": [],
    "raw_response": {"text": "mocked"},
}


class ScanViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="scan@example.com",
            name="Scan User",
            password="testpass123",
        )

    @patch("apps.scanner.views.scan_label", return_value=dict(PARSED_PAYLOAD))
    def test_scan_happy_path(self, mock_scan):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            "/api/scanner/scan/",
            {"image": _png_upload()},
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        data = response.data["data"]
        self.assertEqual(data["product_name"], "Yogur")
        self.assertEqual(data["kcal"], 100)
        self.assertEqual(data["risk_level"], "contains")
        self.assertEqual(data["triggered_conditions"], ["lactose"])
        self.assertEqual(data["hidden_ingredients"], [])
        self.assertFalse(data["cross_contamination_warning"])
        self.assertEqual(ScanEntry.objects.count(), 1)
        scan = ScanEntry.objects.first()
        self.assertEqual(scan.user, self.user)
        # View must pass the authenticated user to scan_label.
        called_user = mock_scan.call_args.args[1]
        self.assertEqual(called_user, self.user)

    def test_scan_unauthenticated(self):
        response = self.client.post(
            "/api/scanner/scan/",
            {"image": _png_upload()},
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_scan_missing_image(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post("/api/scanner/scan/", {}, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch("apps.scanner.views.scan_label")
    def test_scan_service_error_returns_502(self, mock_scan):
        from apps.scanner.services import ScannerServiceError

        mock_scan.side_effect = ScannerServiceError("boom")
        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            "/api/scanner/scan/",
            {"image": _png_upload()},
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_502_BAD_GATEWAY)


class ScanHistoryViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="hist@example.com",
            name="Hist User",
            password="testpass123",
        )
        self.other = User.objects.create_user(
            email="other@example.com",
            name="Other",
            password="testpass123",
        )
        ScanEntry.objects.create(
            user=self.user, image=_png_upload(), product_name="Mine"
        )
        ScanEntry.objects.create(
            user=self.other, image=_png_upload(), product_name="Theirs"
        )

    def test_history_returns_only_own(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/scanner/history/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        names = [s["product_name"] for s in response.data["data"]]
        self.assertIn("Mine", names)
        self.assertNotIn("Theirs", names)

    def test_history_unauthenticated(self):
        response = self.client.get("/api/scanner/history/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_history_limit(self):
        for i in range(3):
            ScanEntry.objects.create(
                user=self.user, image=_png_upload(), product_name=f"P{i}"
            )
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/scanner/history/?limit=2")
        self.assertEqual(len(response.data["data"]), 2)


class ScanDetailViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="d@example.com",
            name="D",
            password="testpass123",
        )
        self.other = User.objects.create_user(
            email="o@example.com",
            name="O",
            password="testpass123",
        )
        self.scan = ScanEntry.objects.create(user=self.user, image=_png_upload())
        self.other_scan = ScanEntry.objects.create(user=self.other, image=_png_upload())

    def test_retrieve_own(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f"/api/scanner/{self.scan.pk}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_retrieve_others_returns_404(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f"/api/scanner/{self.other_scan.pk}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_own(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f"/api/scanner/{self.scan.pk}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(ScanEntry.objects.filter(pk=self.scan.pk).exists())

    def test_delete_others_returns_404(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f"/api/scanner/{self.other_scan.pk}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(ScanEntry.objects.filter(pk=self.other_scan.pk).exists())
