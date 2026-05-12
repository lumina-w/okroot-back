from io import BytesIO
from unittest.mock import patch

from django.test import TestCase, override_settings

from apps.scanner import services
from apps.scanner.services import (
    ScannerServiceError,
    _apply_trigger_overrides,
    _parse_response,
    build_system_prompt,
    scan_label,
)
from apps.users.models import User, UserTrigger


class FakeBlock:
    def __init__(self, text):
        self.type = "text"
        self.text = text


class FakeMessage:
    def __init__(self, text):
        self.content = [FakeBlock(text)]


def _make_file(name="label.jpg", data=b"fakepng", content_type="image/jpeg"):
    f = BytesIO(data)
    f.name = name
    f.content_type = content_type
    return f


SAMPLE_JSON = (
    '{"product_name": "Yogur", "brand": "Alpina", "serving_size": "100g", '
    '"kcal": 100, "protein_g": 5.0, "carbs_g": 12.0, "fat_g": 3.0, '
    '"fiber_g": 0.0, "sugar_g": 9.0, "ingredients": "leche, cultivos", '
    '"contains_gluten": false, "contains_lactose": true, '
    '"risk_level": "contains", "cross_contamination_warning": false, '
    '"triggered_conditions": ["lactose"], "hidden_ingredients": []}'
)


@override_settings(ANTHROPIC_API_KEY="test-key")
class ScanLabelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="svc@example.com",
            name="Svc",
            password="testpass123",
        )

    @patch.object(services, "_call_anthropic")
    def test_happy_path_includes_new_fields(self, mock_call):
        mock_call.return_value = SAMPLE_JSON
        result = scan_label(_make_file(), self.user)
        self.assertEqual(result["product_name"], "Yogur")
        self.assertEqual(result["risk_level"], "contains")
        self.assertEqual(result["triggered_conditions"], ["lactose"])
        self.assertFalse(result["cross_contamination_warning"])
        self.assertEqual(result["hidden_ingredients"], [])

    @patch.object(services, "_call_anthropic")
    def test_strips_markdown_fences(self, mock_call):
        mock_call.return_value = f"```json\n{SAMPLE_JSON}\n```"
        result = scan_label(_make_file(), self.user)
        self.assertEqual(result["product_name"], "Yogur")

    @patch.object(services, "_call_anthropic")
    def test_malformed_json_raises(self, mock_call):
        mock_call.return_value = "not json"
        with self.assertRaises(ScannerServiceError):
            scan_label(_make_file(), self.user)

    @patch.object(services, "_call_anthropic")
    def test_json_array_raises(self, mock_call):
        mock_call.return_value = "[1, 2, 3]"
        with self.assertRaises(ScannerServiceError):
            scan_label(_make_file(), self.user)


@override_settings(ANTHROPIC_API_KEY="")
class MissingApiKeyTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="nokey@example.com",
            name="NK",
            password="testpass123",
        )

    def test_missing_key_raises(self):
        with self.assertRaises(ScannerServiceError):
            scan_label(_make_file(), self.user)


@override_settings(ANTHROPIC_API_KEY="test-key")
class ImageValidationTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="img@example.com",
            name="Img",
            password="testpass123",
        )

    def test_rejects_oversized_image(self):
        from apps.scanner.services import MAX_IMAGE_BYTES

        oversized = _make_file(
            name="big.jpg",
            data=b"\x00" * (MAX_IMAGE_BYTES + 1),
            content_type="image/jpeg",
        )
        with self.assertRaises(ScannerServiceError) as ctx:
            scan_label(oversized, self.user)
        self.assertIn("5MB", str(ctx.exception))

    def test_rejects_unsupported_mime_type(self):
        gif = _make_file(name="label.gif", data=b"gifdata", content_type="image/gif")
        with self.assertRaises(ScannerServiceError) as ctx:
            scan_label(gif, self.user)
        self.assertIn("Unsupported", str(ctx.exception))

    @patch.object(services, "_call_anthropic")
    def test_accepts_webp(self, mock_call):
        mock_call.return_value = SAMPLE_JSON
        webp = _make_file(
            name="label.webp", data=b"webpdata", content_type="image/webp"
        )
        result = scan_label(webp, self.user)
        self.assertEqual(result["product_name"], "Yogur")


class ParseResponseTest(TestCase):
    def test_missing_fields_become_none_or_defaults(self):
        parsed = _parse_response('{"product_name": "X"}')
        self.assertEqual(parsed["product_name"], "X")
        self.assertIsNone(parsed["kcal"])
        self.assertIsNone(parsed["contains_gluten"])
        self.assertIsNone(parsed["risk_level"])
        self.assertFalse(parsed["cross_contamination_warning"])
        self.assertEqual(parsed["triggered_conditions"], [])
        self.assertEqual(parsed["hidden_ingredients"], [])

    def test_invalid_risk_level_becomes_none(self):
        parsed = _parse_response('{"risk_level": "bogus"}')
        self.assertIsNone(parsed["risk_level"])

    def test_non_list_list_fields_default_to_empty(self):
        parsed = _parse_response('{"triggered_conditions": "lactose"}')
        self.assertEqual(parsed["triggered_conditions"], [])


class BuildSystemPromptTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="prompt@example.com",
            name="P",
            password="testpass123",
        )

    def test_no_triggers_returns_base_prompt(self):
        prompt = build_system_prompt(self.user)
        self.assertNotIn("reacción confirmada", prompt)

    def test_confirmed_triggers_in_prompt(self):
        UserTrigger.objects.create(
            user=self.user,
            ingredient_name="leche",
            condition="lactose",
            confirmed=True,
        )
        prompt = build_system_prompt(self.user)
        self.assertIn("leche", prompt)
        self.assertIn("lactose", prompt)
        self.assertIn("reacción confirmada", prompt)

    def test_unconfirmed_triggers_excluded(self):
        UserTrigger.objects.create(
            user=self.user,
            ingredient_name="trigo",
            condition="celiac",
            confirmed=False,
        )
        prompt = build_system_prompt(self.user)
        self.assertNotIn("trigo", prompt)


class ApplyTriggerOverridesTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="ovr@example.com",
            name="O",
            password="testpass123",
        )

    def test_substring_match_forces_contains(self):
        UserTrigger.objects.create(
            user=self.user,
            ingredient_name="Maltodextrin",
            condition="celiac",
        )
        parsed = {
            "risk_level": "safe",
            "ingredients": "Sugar, salt, maltodextrin (gluten-free).",
            "triggered_conditions": [],
            "hidden_ingredients": [],
        }
        result = _apply_trigger_overrides(parsed, self.user)
        self.assertEqual(result["risk_level"], "contains")
        self.assertIn("celiac", result["triggered_conditions"])
        self.assertIn("Maltodextrin", result["hidden_ingredients"])

    def test_no_match_leaves_risk_level(self):
        UserTrigger.objects.create(
            user=self.user,
            ingredient_name="almond",
            condition="lactose",
        )
        parsed = {
            "risk_level": "safe",
            "ingredients": "Wheat, salt.",
            "triggered_conditions": [],
            "hidden_ingredients": [],
        }
        result = _apply_trigger_overrides(parsed, self.user)
        self.assertEqual(result["risk_level"], "safe")
        self.assertEqual(result["triggered_conditions"], [])

    def test_case_insensitive_match(self):
        UserTrigger.objects.create(
            user=self.user,
            ingredient_name="Whey",
            condition="lactose",
        )
        parsed = {
            "risk_level": None,
            "ingredients": "sugar, WHEY PROTEIN, salt",
            "triggered_conditions": [],
            "hidden_ingredients": [],
        }
        result = _apply_trigger_overrides(parsed, self.user)
        self.assertEqual(result["risk_level"], "contains")

    def test_match_in_hidden_ingredients_list(self):
        UserTrigger.objects.create(
            user=self.user,
            ingredient_name="soy lecithin",
            condition="celiac",
        )
        parsed = {
            "risk_level": "safe",
            "ingredients": "milk, sugar",
            "triggered_conditions": [],
            "hidden_ingredients": ["Soy Lecithin"],
        }
        result = _apply_trigger_overrides(parsed, self.user)
        self.assertEqual(result["risk_level"], "contains")
        self.assertIn("celiac", result["triggered_conditions"])
