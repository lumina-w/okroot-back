"""End-to-end integration tests for the trigger-aware scan pipeline.

These exercise the full POST /api/scanner/scan/ → ScanEntry persistence
flow with Anthropic mocked, complementing the unit-level tests in
test_services.py.
"""

from io import BytesIO
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase

from apps.scanner.models import ScanEntry
from apps.users.models import User, UserTrigger


def _png_upload(name="label.png"):
    buf = BytesIO()
    Image.new("RGB", (10, 10), color="white").save(buf, format="PNG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")


def _claude_response(**overrides):
    """Render a JSON string mimicking Claude's parsed output."""
    import json

    payload = {
        "product_name": "Galletas",
        "brand": "TestBrand",
        "serving_size": "30g",
        "kcal": 150,
        "protein_g": 3.0,
        "carbs_g": 22.0,
        "fat_g": 5.0,
        "fiber_g": 1.0,
        "sugar_g": 8.0,
        "ingredients": "harina de trigo, azúcar, aceite",
        "contains_gluten": True,
        "contains_lactose": False,
        "risk_level": "contains",
        "cross_contamination_warning": False,
        "triggered_conditions": ["celiac"],
        "hidden_ingredients": [],
    }
    payload.update(overrides)
    return json.dumps(payload)


@override_settings(ANTHROPIC_API_KEY="test-key")
class ScannerLayeredPipelineTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="layer@example.com",
            name="Layer",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)

    @patch("apps.scanner.services._call_anthropic")
    def test_risk_level_persisted_for_each_enum_value(self, mock_call):
        for level in ("safe", "trace_risk", "contains", "unknown"):
            mock_call.return_value = _claude_response(
                risk_level=level,
                triggered_conditions=[],
                hidden_ingredients=[],
            )
            response = self.client.post(
                "/api/scanner/scan/",
                {"image": _png_upload()},
                format="multipart",
            )
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            scan = ScanEntry.objects.latest("created_at")
            self.assertEqual(scan.risk_level, level)

    @patch("apps.scanner.services._call_anthropic")
    def test_confirmed_trigger_forces_contains_even_if_llm_says_safe(self, mock_call):
        UserTrigger.objects.create(
            user=self.user,
            ingredient_name="maltodextrina",
            condition="celiac",
        )
        # LLM mistakenly says safe; ingredients contain maltodextrina.
        mock_call.return_value = _claude_response(
            risk_level="safe",
            ingredients="azúcar, sal, maltodextrina, almidón",
            triggered_conditions=[],
            hidden_ingredients=[],
        )
        response = self.client.post(
            "/api/scanner/scan/",
            {"image": _png_upload()},
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        scan = ScanEntry.objects.latest("created_at")
        self.assertEqual(scan.risk_level, "contains")
        self.assertIn("celiac", scan.triggered_conditions)
        self.assertIn("maltodextrina", scan.hidden_ingredients)

    @patch("apps.scanner.services._call_anthropic")
    def test_unconfirmed_trigger_does_not_override(self, mock_call):
        UserTrigger.objects.create(
            user=self.user,
            ingredient_name="soja",
            condition="lactose",
            confirmed=False,
        )
        mock_call.return_value = _claude_response(
            risk_level="safe",
            ingredients="soja, agua",
            triggered_conditions=[],
            hidden_ingredients=[],
        )
        response = self.client.post(
            "/api/scanner/scan/",
            {"image": _png_upload()},
            format="multipart",
        )
        scan = ScanEntry.objects.latest("created_at")
        self.assertEqual(scan.risk_level, "safe")
        self.assertEqual(scan.triggered_conditions, [])

    @patch("apps.scanner.services._call_anthropic")
    def test_cross_contamination_warning_persisted(self, mock_call):
        mock_call.return_value = _claude_response(
            cross_contamination_warning=True,
        )
        response = self.client.post(
            "/api/scanner/scan/",
            {"image": _png_upload()},
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        scan = ScanEntry.objects.latest("created_at")
        self.assertTrue(scan.cross_contamination_warning)
        self.assertTrue(response.data["data"]["cross_contamination_warning"])

    @patch("apps.scanner.services._call_anthropic")
    def test_triggered_conditions_and_hidden_ingredients_persisted(self, mock_call):
        mock_call.return_value = _claude_response(
            triggered_conditions=["celiac", "lactose"],
            hidden_ingredients=["suero lácteo", "maltodextrina"],
        )
        response = self.client.post(
            "/api/scanner/scan/",
            {"image": _png_upload()},
            format="multipart",
        )
        scan = ScanEntry.objects.latest("created_at")
        self.assertEqual(scan.triggered_conditions, ["celiac", "lactose"])
        self.assertEqual(
            scan.hidden_ingredients,
            ["suero lácteo", "maltodextrina"],
        )
        # The serialized response mirrors what the DB has.
        self.assertEqual(
            response.data["data"]["triggered_conditions"],
            ["celiac", "lactose"],
        )

    @patch("apps.scanner.services._call_anthropic")
    def test_triggered_conditions_dedup_when_post_process_matches(self, mock_call):
        UserTrigger.objects.create(
            user=self.user,
            ingredient_name="leche",
            condition="lactose",
        )
        # LLM already flagged lactose; post-process must not duplicate it.
        mock_call.return_value = _claude_response(
            risk_level="contains",
            ingredients="leche, azúcar",
            triggered_conditions=["lactose"],
            hidden_ingredients=[],
        )
        response = self.client.post(
            "/api/scanner/scan/",
            {"image": _png_upload()},
            format="multipart",
        )
        scan = ScanEntry.objects.latest("created_at")
        self.assertEqual(scan.triggered_conditions, ["lactose"])
