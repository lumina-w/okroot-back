"""End-to-end integration tests for the trigger-aware scan pipeline.

These exercise the full ``POST /api/scanner/analyze/`` → ``ScanEntry``
persistence flow with the Anthropic SDK mocked at the
``anthropic.Anthropic`` class.
"""

import base64
from unittest.mock import MagicMock, patch

from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from apps.scanner.models import ScanEntry
from apps.users.models import User, UserTrigger

ANALYZE_URL = "/api/scanner/analyze/"

# Minimal valid JPEG bytes (magic header + padding) so image validation passes.
_JPEG_MAGIC = bytes([0xFF, 0xD8, 0xFF, 0xE0]) + b"\x00" * 20
VALID_JPEG_B64 = base64.b64encode(_JPEG_MAGIC).decode()


_PROMPT_TEMPLATE = (
    "NOMBRE: {product_name}\n"
    "VEREDICTO: {risk_level}\n"
    "RIESGO_TRAZAS: {trazas}\n"
    "CONDICIONES_AFECTADAS: {conditions}\n"
    "INGREDIENTES_PROBLEMA: {hidden}\n"
    "RAZON: {ingredients}"
)


def _claude_text(**overrides) -> str:
    """Plain-text Claude response in the exact format the parser expects."""
    payload = {
        "product_name": "Galletas",
        "risk_level": ScanEntry.RISK_SAFE,
        "trazas": "no",
        "conditions": "ninguna",
        "hidden": "ninguno",
        "ingredients": "harina de trigo, azúcar, aceite",
    }
    payload.update(overrides)

    # `conditions` and `hidden` may be passed as lists for convenience.
    if isinstance(payload["conditions"], list):
        payload["conditions"] = (
            ", ".join(payload["conditions"]) if payload["conditions"] else "ninguna"
        )
    if isinstance(payload["hidden"], list):
        payload["hidden"] = (
            ", ".join(payload["hidden"]) if payload["hidden"] else "ninguno"
        )

    return _PROMPT_TEMPLATE.format(**payload)


def _mock_anthropic_response(text: str) -> MagicMock:
    """Build a MagicMock matching the shape `analyze_scan_image` reads."""
    msg = MagicMock()
    msg.content = [MagicMock(text=text)]
    msg.usage.input_tokens = 100
    msg.usage.output_tokens = 50
    client = MagicMock()
    client.messages.create.return_value = msg
    return client


def _post_image(client, *, payload_overrides=None):
    body = {"image_base64": VALID_JPEG_B64, "media_type": "image/jpeg"}
    if payload_overrides:
        body.update(payload_overrides)
    return client.post(ANALYZE_URL, body, format="json")


@override_settings(ANTHROPIC_API_KEY="test-key")
class ScannerLayeredPipelineTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="layer@example.com",
            name="Layer",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)

    def test_risk_level_persisted_for_each_enum_value(self):
        for level in (
            ScanEntry.RISK_SAFE,
            ScanEntry.RISK_TRACE,
            ScanEntry.RISK_CONTAINS,
            ScanEntry.RISK_UNKNOWN,
        ):
            mock_client = _mock_anthropic_response(_claude_text(risk_level=level))
            with patch(
                "apps.scanner.services.anthropic.Anthropic", return_value=mock_client
            ):
                response = _post_image(self.client)
            self.assertEqual(response.status_code, status.HTTP_201_CREATED, level)
            scan = ScanEntry.objects.latest("created_at")
            self.assertEqual(scan.risk_level, level)

    def test_confirmed_trigger_forces_contains_even_if_llm_says_safe(self):
        UserTrigger.objects.create(
            user=self.user,
            ingredient_name="maltodextrina",
            condition="celiac",
        )
        # LLM mistakenly says safe; raw text mentions maltodextrina.
        text = _claude_text(
            risk_level=ScanEntry.RISK_SAFE,
            ingredients="azúcar, sal, maltodextrina, almidón",
        )
        mock_client = _mock_anthropic_response(text)
        with patch(
            "apps.scanner.services.anthropic.Anthropic", return_value=mock_client
        ):
            response = _post_image(self.client)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        scan = ScanEntry.objects.latest("created_at")
        self.assertEqual(scan.risk_level, ScanEntry.RISK_CONTAINS)
        # The trigger ingredient is appended to hidden_ingredients by the
        # post-processing pass.
        self.assertIn("maltodextrina", scan.hidden_ingredients)

    def test_unconfirmed_trigger_does_not_override(self):
        UserTrigger.objects.create(
            user=self.user,
            ingredient_name="soja",
            condition="lactose",
            confirmed=False,
        )
        # personal_triggers only includes confirmed=True rows, so the LLM
        # verdict is the final answer.
        text = _claude_text(
            risk_level=ScanEntry.RISK_SAFE,
            ingredients="soja, agua",
        )
        mock_client = _mock_anthropic_response(text)
        with patch(
            "apps.scanner.services.anthropic.Anthropic", return_value=mock_client
        ):
            _post_image(self.client)

        scan = ScanEntry.objects.latest("created_at")
        self.assertEqual(scan.risk_level, ScanEntry.RISK_SAFE)
        self.assertEqual(scan.triggered_conditions, [])

    def test_cross_contamination_warning_persisted(self):
        text = _claude_text(trazas="sí")
        mock_client = _mock_anthropic_response(text)
        with patch(
            "apps.scanner.services.anthropic.Anthropic", return_value=mock_client
        ):
            response = _post_image(self.client)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        scan = ScanEntry.objects.latest("created_at")
        self.assertTrue(scan.cross_contamination_warning)
        self.assertTrue(response.data["data"]["cross_contamination_warning"])

    def test_triggered_conditions_and_hidden_ingredients_persisted(self):
        text = _claude_text(
            risk_level=ScanEntry.RISK_CONTAINS,
            conditions=["celiac", "lactose"],
            hidden=["suero lácteo", "maltodextrina"],
        )
        mock_client = _mock_anthropic_response(text)
        with patch(
            "apps.scanner.services.anthropic.Anthropic", return_value=mock_client
        ):
            response = _post_image(self.client)

        scan = ScanEntry.objects.latest("created_at")
        self.assertEqual(scan.triggered_conditions, ["celiac", "lactose"])
        self.assertEqual(
            scan.hidden_ingredients, ["suero lácteo", "maltodextrina"]
        )
        self.assertEqual(
            response.data["data"]["triggered_conditions"],
            ["celiac", "lactose"],
        )

    def test_triggered_conditions_dedup_when_post_process_matches(self):
        UserTrigger.objects.create(
            user=self.user,
            ingredient_name="leche",
            condition="lactose",
        )
        # LLM already flagged lactose; post-process must not append a
        # duplicate hidden_ingredients entry for "leche".
        text = _claude_text(
            risk_level=ScanEntry.RISK_CONTAINS,
            ingredients="leche, azúcar",
            conditions=["lactose"],
            hidden=["leche"],
        )
        mock_client = _mock_anthropic_response(text)
        with patch(
            "apps.scanner.services.anthropic.Anthropic", return_value=mock_client
        ):
            _post_image(self.client)

        scan = ScanEntry.objects.latest("created_at")
        self.assertEqual(scan.triggered_conditions, ["lactose"])
        # Only one "leche" entry — the post-process should not duplicate it.
        self.assertEqual(
            [h.lower() for h in scan.hidden_ingredients].count("leche"), 1
        )
