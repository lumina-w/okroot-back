import base64
import json
import mimetypes

from django.conf import settings

PARSE_PROMPT = (
    'You are a nutrition label parser for a celiac/diabetic/lactose-intolerant '
    'app. Extract data from the food label image and return ONLY a single JSON '
    'object with these exact keys (use null when a field is not visible):\n'
    '{\n'
    '  "product_name": str,\n'
    '  "brand": str,\n'
    '  "serving_size": str,\n'
    '  "kcal": int,\n'
    '  "protein_g": float,\n'
    '  "carbs_g": float,\n'
    '  "fat_g": float,\n'
    '  "fiber_g": float,\n'
    '  "sugar_g": float,\n'
    '  "ingredients": str,\n'
    '  "contains_gluten": bool,\n'
    '  "contains_lactose": bool\n'
    '}\n'
    'All macros are PER SERVING. Set contains_gluten/contains_lactose by '
    'inspecting the ingredients list — if uncertain, return null. No extra '
    'text, no markdown fences, just the JSON object.'
)

PARSED_FIELDS = (
    'product_name', 'brand', 'serving_size',
    'kcal', 'protein_g', 'carbs_g', 'fat_g', 'fiber_g', 'sugar_g',
    'ingredients', 'contains_gluten', 'contains_lactose',
)


class ScannerServiceError(Exception):
    pass


def scan_label(image_file) -> dict:
    """Send a Django file-like image to Claude and return parsed nutrition data.

    Returns a dict with PARSED_FIELDS plus a 'raw_response' key holding the
    model's text response for debugging.
    """
    if not settings.ANTHROPIC_API_KEY:
        raise ScannerServiceError('ANTHROPIC_API_KEY is not configured.')

    image_b64, media_type = _encode_image(image_file)
    raw_text = _call_anthropic(image_b64, media_type)
    parsed = _parse_response(raw_text)
    parsed['raw_response'] = {'text': raw_text}
    return parsed


def _encode_image(image_file) -> tuple[str, str]:
    image_file.seek(0)
    data = image_file.read()
    image_file.seek(0)
    media_type = (
        getattr(image_file, 'content_type', None)
        or mimetypes.guess_type(getattr(image_file, 'name', '') or '')[0]
        or 'image/jpeg'
    )
    return base64.b64encode(data).decode('ascii'), media_type


def _call_anthropic(image_b64: str, media_type: str) -> str:
    import anthropic

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    message = client.messages.create(
        model='claude-sonnet-4-6',
        max_tokens=1024,
        messages=[{
            'role': 'user',
            'content': [
                {
                    'type': 'image',
                    'source': {
                        'type': 'base64',
                        'media_type': media_type,
                        'data': image_b64,
                    },
                },
                {'type': 'text', 'text': PARSE_PROMPT},
            ],
        }],
    )
    blocks = [b.text for b in message.content if getattr(b, 'type', None) == 'text']
    if not blocks:
        raise ScannerServiceError('Empty response from Anthropic.')
    return blocks[0].strip()


def _parse_response(raw_text: str) -> dict:
    text = raw_text.strip()
    if text.startswith('```'):
        text = text.split('```', 2)[1]
        if text.startswith('json'):
            text = text[4:]
        text = text.strip().rstrip('`').strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ScannerServiceError(f'Malformed JSON from Anthropic: {exc}') from exc
    if not isinstance(data, dict):
        raise ScannerServiceError('Anthropic response was not a JSON object.')
    return {field: data.get(field) for field in PARSED_FIELDS}
