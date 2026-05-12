from io import BytesIO
from unittest.mock import patch

from django.test import TestCase, override_settings

from apps.scanner import services
from apps.scanner.services import ScannerServiceError, _parse_response, scan_label


class FakeBlock:
    def __init__(self, text):
        self.type = 'text'
        self.text = text


class FakeMessage:
    def __init__(self, text):
        self.content = [FakeBlock(text)]


def _make_file(name='label.jpg', data=b'fakepng', content_type='image/jpeg'):
    f = BytesIO(data)
    f.name = name
    f.content_type = content_type
    return f


SAMPLE_JSON = (
    '{"product_name": "Yogur", "brand": "Alpina", "serving_size": "100g", '
    '"kcal": 100, "protein_g": 5.0, "carbs_g": 12.0, "fat_g": 3.0, '
    '"fiber_g": 0.0, "sugar_g": 9.0, "ingredients": "leche, cultivos", '
    '"contains_gluten": false, "contains_lactose": true}'
)


@override_settings(ANTHROPIC_API_KEY='test-key')
class ScanLabelTest(TestCase):
    @patch.object(services, '_call_anthropic')
    def test_happy_path(self, mock_call):
        mock_call.return_value = SAMPLE_JSON
        result = scan_label(_make_file())
        self.assertEqual(result['product_name'], 'Yogur')
        self.assertEqual(result['kcal'], 100)
        self.assertFalse(result['contains_gluten'])
        self.assertTrue(result['contains_lactose'])
        self.assertIn('raw_response', result)

    @patch.object(services, '_call_anthropic')
    def test_strips_markdown_fences(self, mock_call):
        mock_call.return_value = f'```json\n{SAMPLE_JSON}\n```'
        result = scan_label(_make_file())
        self.assertEqual(result['product_name'], 'Yogur')

    @patch.object(services, '_call_anthropic')
    def test_malformed_json_raises(self, mock_call):
        mock_call.return_value = 'not json'
        with self.assertRaises(ScannerServiceError):
            scan_label(_make_file())

    @patch.object(services, '_call_anthropic')
    def test_json_array_raises(self, mock_call):
        mock_call.return_value = '[1, 2, 3]'
        with self.assertRaises(ScannerServiceError):
            scan_label(_make_file())


@override_settings(ANTHROPIC_API_KEY='')
class MissingApiKeyTest(TestCase):
    def test_missing_key_raises(self):
        with self.assertRaises(ScannerServiceError):
            scan_label(_make_file())


class ParseResponseTest(TestCase):
    def test_missing_fields_become_none(self):
        parsed = _parse_response('{"product_name": "X"}')
        self.assertEqual(parsed['product_name'], 'X')
        self.assertIsNone(parsed['kcal'])
        self.assertIsNone(parsed['contains_gluten'])
