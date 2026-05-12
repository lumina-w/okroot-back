import base64
import json
import mimetypes

from django.conf import settings

RISK_LEVELS = ("safe", "trace_risk", "contains", "unknown")
ALLOWED_MIME_TYPES = ("image/jpeg", "image/png", "image/webp")
MAX_IMAGE_BYTES = 5 * 1024 * 1024
ANTHROPIC_TIMEOUT_SECONDS = 30.0

BASE_PROMPT = (
    "You are a nutrition label parser for a celiac/diabetic/lactose-intolerant "
    "app. Extract data from the food label image and return ONLY a single JSON "
    "object with these exact keys (use null when a field is not visible):\n"
    "{\n"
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
    '  "contains_lactose": bool,\n'
    '  "risk_level": "safe" | "trace_risk" | "contains" | "unknown",\n'
    '  "cross_contamination_warning": bool,\n'
    '  "triggered_conditions": ["celiac" | "diabetes" | "lactose", ...],\n'
    '  "hidden_ingredients": [str, ...]\n'
    "}\n"
    'risk_level rules: "contains" if a problematic ingredient is listed; '
    '"trace_risk" if the label warns of possible cross-contamination; '
    '"safe" only when ingredients are unambiguously safe; "unknown" '
    "otherwise. cross_contamination_warning is true if the label mentions "
    "shared facilities/equipment with allergens. hidden_ingredients lists "
    "ingredients that could affect celiac/diabetic/lactose users but are "
    'phrased ambiguously (e.g. "natural flavors", "maltodextrin", "whey"). '
    "All macros are PER SERVING. No extra text, no markdown fences."
)

PARSED_FIELDS = (
    "product_name",
    "brand",
    "serving_size",
    "kcal",
    "protein_g",
    "carbs_g",
    "fat_g",
    "fiber_g",
    "sugar_g",
    "ingredients",
    "contains_gluten",
    "contains_lactose",
    "risk_level",
    "cross_contamination_warning",
    "triggered_conditions",
    "hidden_ingredients",
)

LIST_FIELDS = ("triggered_conditions", "hidden_ingredients")


class ScannerServiceError(Exception):
    pass


def build_system_prompt(user) -> str:
    """Return the parsing prompt augmented with the user's confirmed triggers."""
    from apps.users.models import UserTrigger

    triggers = list(
        UserTrigger.objects.filter(user=user, confirmed=True).values_list(
            "ingredient_name", "condition"
        )
    )
    if not triggers:
        return BASE_PROMPT
    rendered = ", ".join(f"{name} ({condition})" for name, condition in triggers)
    addendum = (
        "\n\nIngredientes con reacción confirmada por usuario: "
        f"{rendered}. Si alguno aparece en la etiqueta (incluso como "
        'ingrediente oculto o derivado), responde con risk_level="contains", '
        "añade la condición correspondiente a triggered_conditions, y lista "
        "el ingrediente en hidden_ingredients."
    )
    return BASE_PROMPT + addendum


def scan_label(image_file, user) -> dict:
    """Send a Django file-like image to Claude and return parsed nutrition data.

    Applies user-specific trigger awareness in both the prompt and a
    deterministic post-process step that forces risk_level='contains' when a
    confirmed trigger appears as a case-insensitive substring of the parsed
    ingredients/hidden_ingredients.
    """
    if not settings.ANTHROPIC_API_KEY:
        raise ScannerServiceError("ANTHROPIC_API_KEY is not configured.")

    image_b64, media_type = _encode_image(image_file)
    prompt = build_system_prompt(user)
    raw_text = _call_anthropic(image_b64, media_type, prompt)
    parsed = _parse_response(raw_text)
    parsed = _apply_trigger_overrides(parsed, user)
    parsed["raw_response"] = {"text": raw_text}
    return parsed


def _apply_trigger_overrides(parsed: dict, user) -> dict:
    """Force risk_level='contains' when any confirmed trigger is detected."""
    from apps.users.models import UserTrigger

    triggers = list(
        UserTrigger.objects.filter(user=user, confirmed=True).values_list(
            "ingredient_name", "condition"
        )
    )
    if not triggers:
        return parsed

    haystack_parts = [parsed.get("ingredients") or ""]
    hidden = parsed.get("hidden_ingredients") or []
    if isinstance(hidden, list):
        haystack_parts.extend(str(item) for item in hidden)
    haystack = "\n".join(haystack_parts).lower()

    triggered = list(parsed.get("triggered_conditions") or [])
    hidden_list = list(hidden) if isinstance(hidden, list) else []
    triggered_any = False
    for name, condition in triggers:
        if not name:
            continue
        if name.lower() in haystack:
            triggered_any = True
            if condition and condition not in triggered:
                triggered.append(condition)
            if name not in hidden_list:
                hidden_list.append(name)

    if triggered_any:
        parsed["risk_level"] = "contains"
        parsed["triggered_conditions"] = triggered
        parsed["hidden_ingredients"] = hidden_list

    return parsed


def _encode_image(image_file) -> tuple[str, str]:
    image_file.seek(0)
    data = image_file.read()
    image_file.seek(0)
    if len(data) > MAX_IMAGE_BYTES:
        raise ScannerServiceError(
            f"Image exceeds {MAX_IMAGE_BYTES // (1024 * 1024)}MB limit."
        )
    media_type = (
        getattr(image_file, "content_type", None)
        or mimetypes.guess_type(getattr(image_file, "name", "") or "")[0]
        or "image/jpeg"
    )
    if media_type not in ALLOWED_MIME_TYPES:
        raise ScannerServiceError(
            f"Unsupported image type: {media_type}. "
            f'Allowed: {", ".join(ALLOWED_MIME_TYPES)}.'
        )
    return base64.b64encode(data).decode("ascii"), media_type


def _call_anthropic(image_b64: str, media_type: str, prompt: str) -> str:
    import anthropic

    client = anthropic.Anthropic(
        api_key=settings.ANTHROPIC_API_KEY,
        timeout=ANTHROPIC_TIMEOUT_SECONDS,
    )
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_b64,
                        },
                    },
                    {"type": "text", "text": prompt},
                ],
            }
        ],
    )
    blocks = [b.text for b in message.content if getattr(b, "type", None) == "text"]
    if not blocks:
        raise ScannerServiceError("Empty response from Anthropic.")
    return blocks[0].strip()


def _parse_response(raw_text: str) -> dict:
    text = raw_text.strip()
    if text.startswith("```"):
        text = text.split("```", 2)[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip().rstrip("`").strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ScannerServiceError(f"Malformed JSON from Anthropic: {exc}") from exc
    if not isinstance(data, dict):
        raise ScannerServiceError("Anthropic response was not a JSON object.")

    out = {}
    for field in PARSED_FIELDS:
        value = data.get(field)
        if field in LIST_FIELDS:
            out[field] = list(value) if isinstance(value, list) else []
        elif field == "risk_level":
            out[field] = value if value in RISK_LEVELS else None
        elif field == "cross_contamination_warning":
            out[field] = bool(value) if value is not None else False
        else:
            out[field] = value
    return out
