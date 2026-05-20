import base64
import logging
import re

import anthropic
from django.conf import settings
from django.utils import timezone

from .models import ScanEntry

logger = logging.getLogger(__name__)

_VALID_CONDITIONS = {"celiac", "lactose", "diabetes"}

_MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB

_IMAGE_SIGNATURES = {
    "image/jpeg": b"\xff\xd8\xff",
    "image/png": b"\x89PNG\r\n\x1a\n",
}

_FALLBACK_ANALYSIS_TEXT = "Servicio de análisis no disponible. Intentá de nuevo."


def _validate_image(image_base64: str, media_type: str) -> None:
    """Decode and validate image bytes. Raises ValueError on any failure."""
    try:
        data = base64.b64decode(image_base64, validate=True)
    except Exception as exc:
        raise ValueError("El contenido no es base64 válido.") from exc

    if len(data) > _MAX_IMAGE_BYTES:
        raise ValueError("La imagen supera el límite de 5MB.")

    if media_type in _IMAGE_SIGNATURES:
        sig = _IMAGE_SIGNATURES[media_type]
        if data[: len(sig)] != sig:
            raise ValueError(
                "El archivo no es una imagen válida o no coincide con el tipo declarado."
            )
    elif media_type == "image/webp":
        if not (len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"):
            raise ValueError("El archivo no es una imagen WebP válida.")


def build_system_prompt(user, personal_triggers=None) -> str:
    lines = [
        "Sos Root, un asistente de nutrición personalizado.",
        "Analizás etiquetas de productos alimenticios para personas con restricciones alimentarias.",
        "Respondé siempre en español.",
        "",
    ]

    conditions = []
    if user.is_celiaca:
        conditions.append(
            "CELIAQUÍA: El usuario ES CELÍACO. Detectá con especial atención ingredientes "
            "problemáticos aunque estén ocultos bajo otros nombres: almidón modificado (sin origen "
            "declarado), proteína vegetal hidrolizada, maltodextrina, salsa de soja, malta, "
            "espelta, kamut, triticale, levadura de cerveza. "
            "Si alguno aparece: VEREDICTO debe ser 'trace_risk' o 'contains'."
        )
    if user.is_diabetica:
        conditions.append(
            "DIABETES: El usuario ES DIABÉTICO. Detectá con especial atención: azúcares añadidos "
            "en todas sus formas (dextrosa, fructosa, jarabe de maíz, maltosa, glucosa, sacarosa, "
            "miel, agave), carbohidratos refinados, harinas blancas, almidones de alto índice "
            "glucémico. Si el contenido de azúcares totales supera 5g por porción: VEREDICTO "
            "'trace_risk' o 'contains'."
        )
    if user.is_lactosa:
        conditions.append(
            "INTOLERANCIA A LA LACTOSA: Detectá con especial atención: suero de leche, caseína, "
            "lactoalbúmina, lactoglobulina, crema, mantequilla, sólidos de leche, leche en polvo, "
            "nata. Si alguno aparece: VEREDICTO debe ser 'trace_risk' o 'contains'. "
            "Solo aceptar 'deslactosado' o 'libre de lactosa' como seguro."
        )

    if conditions:
        lines.append("CONDICIONES DEL USUARIO:")
        for c in conditions:
            lines.append(f"- {c}")
        lines.append("")

    # Complementation logic: only emit guidance for users whose conditions
    # benefit from macronutrient pairing (diabetes is the primary trigger;
    # the combo of all three conditions narrows safe foods enough that
    # pairing matters there too). Skip for users with no condition or only
    # celiac/lactose — for them, ingredient avoidance is the whole story.
    triple_condition = user.is_celiaca and user.is_diabetica and user.is_lactosa
    if user.is_diabetica or triple_condition:
        lines.append("COMPLEMENTACIÓN NUTRICIONAL INTELIGENTE:")
        lines.append(
            "- Si el producto NO contiene ingredientes prohibidos por las condiciones del usuario, "
            "pero por sí solo tiene un perfil nutricional desbalanceado (alto en grasa saturada y "
            "bajo en fibra, o densidad calórica alta sin saciedad, o carbohidratos sin proteína/grasa "
            "buena que modulen la glucosa), NO lo rechaces con 'contains' ni lo apruebes con 'safe'. "
            "Usá VEREDICTO 'needs_complement'."
        )
        lines.append(
            "- needs_complement = el producto no viola ninguna restricción, pero requiere "
            "acompañamiento para que la comida sea adecuada. Ejemplos típicos: embutidos + queso "
            "duro (proteico pero alto en grasa saturada y sin fibra), galletas saladas sin "
            "carbohidrato complejo, frutas dulces solas para un diabético."
        )
        lines.append(
            "- Los complementos sugeridos deben ser CONTEXTUALES a las condiciones del usuario y "
            "al desbalance específico del producto. Ejemplos según el déficit:"
        )
        lines.append(
            "  * Falta fibra y modulador de glucosa → vegetales crudos (apio, zanahoria, pepino) o "
            "frutos secos crudos (almendras, nueces)."
        )
        lines.append(
            "  * Falta grasa insaturada → aguacate, palta, aceite de oliva, frutos secos."
        )
        lines.append(
            "  * Carbohidrato simple sin saciedad → proteína magra o grasa buena que enlentezca "
            "la absorción."
        )
        if triple_condition:
            lines.append(
                "- El usuario tiene LAS TRES condiciones (celíaco + diabético + intolerante a la "
                "lactosa). El queso duro en porciones chicas suele ser tolerado por intolerancia a "
                "lactosa (poca lactosa residual), pero es muy denso en grasa saturada y poco saciante. "
                "Si aparece queso duro junto con embutidos, recomendá needs_complement y sugerí "
                "fibra cruda + grasa insaturada para balancear sin sumar carbohidrato refinado."
            )
        lines.append(
            "- Devolvé entre 1 y 3 complementos, en español, con nombres simples (ej: 'apio', "
            "'almendras', 'palta'). NO inventes complementos para productos ya equilibrados ni "
            "para productos rechazados por contener ingredientes prohibidos."
        )
        lines.append("")

    if personal_triggers:
        lines.append("INGREDIENTES CON REACCIÓN PERSONAL CONFIRMADA POR EL USUARIO:")
        for name in personal_triggers:
            lines.append(f"- {name}")
        lines.append(
            "Si alguno de estos ingredientes aparece en la etiqueta: "
            "VEREDICTO debe ser 'contains' obligatoriamente."
        )
        lines.append("")

    lines += [
        "Respondé SIEMPRE con este formato exacto (una línea por campo):",
        "NOMBRE: [nombre del producto tal como aparece en la etiqueta]",
        "VEREDICTO: [safe / trace_risk / contains / needs_complement / unknown]",
        "RIESGO_TRAZAS: [sí / no]",
        "CONDICIONES_AFECTADAS: [celiac, lactose, diabetes — separados por coma, o 'ninguna']",
        "INGREDIENTES_PROBLEMA: [nombres exactos de ingredientes problemáticos, separados por coma — o 'ninguno']",
        "COMPLEMENTOS_SUGERIDOS: [1 a 3 alimentos para acompañar, separados por coma — o 'ninguno']",
        "RAZON: [2 a 4 oraciones en español explicando el veredicto, como una amiga que sabe de nutrición, sin alarmismo médico]",
        "",
        "Reglas estrictas:",
        "- safe = apto sin restricciones relevantes para las condiciones del usuario.",
        "- trace_risk = puede contener trazas o riesgo de contaminación cruzada.",
        "- contains = contiene ingredientes problemáticos para las condiciones del usuario.",
        "- needs_complement = no viola restricciones pero requiere acompañamiento nutricional.",
        "- unknown = no podés determinarlo (imagen ilegible, no es etiqueta nutricional).",
        "- Si la imagen NO es una etiqueta nutricional: VEREDICTO unknown e indicá que no podés analizar.",
        "- Si la imagen es ilegible o de baja calidad: indicá que se necesita una foto más clara.",
        "- Nunca recomendés ni descartés por precio, marca o apariencia visual.",
        "- Siempre verificá: ingredientes ultraprocesados, conservantes artificiales (BHA, BHT, TBHQ), "
        "endulzantes artificiales (aspartamo, acesulfame-K, sucralosa).",
        "- En CONDICIONES_AFECTADAS usá exactamente estos términos: celiac, lactose, diabetes.",
        "- COMPLEMENTOS_SUGERIDOS sólo lleva valores cuando VEREDICTO es needs_complement; en otros "
        "casos respondé 'ninguno'.",
    ]

    return "\n".join(lines)


def analyze_scan_image(
    *,
    user,
    image_base64: str,
    media_type: str = "image/jpeg",
    idempotency_key=None,
) -> ScanEntry:
    from apps.users.models import UserTrigger

    if idempotency_key is not None:
        existing = ScanEntry.objects.filter(
            user=user, idempotency_key=idempotency_key
        ).first()
        if existing is not None:
            return existing

    # Raises ValueError for bad input — view catches this as 400
    _validate_image(image_base64, media_type)

    personal_triggers = list(
        UserTrigger.objects.filter(user=user, confirmed=True).values_list(
            "ingredient_name", flat=True
        )
    )

    system_prompt = build_system_prompt(user, personal_triggers=personal_triggers)

    try:
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY, timeout=30.0)
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_base64,
                            },
                        },
                        {
                            "type": "text",
                            "text": "Analizá esta etiqueta nutricional.",
                        },
                    ],
                }
            ],
        )
    except Exception as exc:
        logger.error("Anthropic scan error (user=%s): %s", user.pk, exc)
        return ScanEntry.objects.create(
            user=user,
            product_name="Desconocido",
            verdict=ScanEntry.VERDICT_UNKNOWN,
            risk_level=ScanEntry.RISK_UNKNOWN,
            cross_contamination_warning=False,
            triggered_conditions=[],
            hidden_ingredients=[],
            analysis_text=_FALLBACK_ANALYSIS_TEXT,
            tokens_used=None,
            idempotency_key=idempotency_key,
            synced_at=timezone.now() if idempotency_key is not None else None,
        )

    tokens_used = response.usage.input_tokens + response.usage.output_tokens
    raw_text = response.content[0].text

    product_name = "Desconocido"
    risk_level = ScanEntry.RISK_UNKNOWN
    cross_contamination_warning = False
    triggered_conditions = []
    hidden_ingredients = []
    suggested_complements = []
    analysis_text = raw_text

    in_razon = False
    razon_lines = []

    for line in raw_text.splitlines():
        stripped = line.strip()

        if in_razon:
            if stripped:
                razon_lines.append(stripped)
            continue

        if re.match(r"^NOMBRE:", stripped):
            product_name = stripped[7:].strip()

        elif re.match(r"^VEREDICTO:", stripped):
            candidate = stripped[10:].strip().lower()
            if candidate in (
                ScanEntry.RISK_SAFE,
                ScanEntry.RISK_TRACE,
                ScanEntry.RISK_CONTAINS,
                ScanEntry.RISK_NEEDS_COMPLEMENT,
                ScanEntry.RISK_UNKNOWN,
            ):
                risk_level = candidate

        elif re.match(r"^RIESGO_TRAZAS:", stripped):
            val = stripped[14:].strip().lower()
            cross_contamination_warning = val in ("sí", "si")

        elif re.match(r"^CONDICIONES_AFECTADAS:", stripped):
            raw = stripped[22:].strip()
            if raw.lower() != "ninguna":
                triggered_conditions = [
                    c.strip().lower()
                    for c in raw.split(",")
                    if c.strip().lower() in _VALID_CONDITIONS
                ]

        elif re.match(r"^INGREDIENTES_PROBLEMA:", stripped):
            raw = stripped[22:].strip()
            if raw.lower() != "ninguno":
                hidden_ingredients = [i.strip() for i in raw.split(",") if i.strip()]

        elif re.match(r"^COMPLEMENTOS_SUGERIDOS:", stripped):
            raw = stripped[23:].strip()
            if raw.lower() != "ninguno":
                suggested_complements = [
                    c.strip() for c in raw.split(",") if c.strip()
                ][:3]

        elif re.match(r"^RAZON:", stripped):
            first = stripped[6:].strip()
            if first:
                razon_lines.append(first)
            in_razon = True

    if razon_lines:
        analysis_text = " ".join(razon_lines)

    # Enforce contains if any confirmed personal trigger appears in the raw text
    raw_lower = raw_text.lower()
    for trigger in personal_triggers:
        if trigger.lower() in raw_lower:
            risk_level = ScanEntry.RISK_CONTAINS
            if not any(trigger.lower() == h.lower() for h in hidden_ingredients):
                hidden_ingredients.append(trigger)

    # Complements only make sense when the verdict is needs_complement.
    # If the model produced complements but landed on a different verdict
    # (or a personal trigger overrode it to contains), drop them.
    if risk_level != ScanEntry.RISK_NEEDS_COMPLEMENT:
        suggested_complements = []

    verdict = ScanEntry.RISK_TO_VERDICT.get(risk_level, ScanEntry.VERDICT_UNKNOWN)

    return ScanEntry.objects.create(
        user=user,
        product_name=product_name,
        verdict=verdict,
        risk_level=risk_level,
        cross_contamination_warning=cross_contamination_warning,
        triggered_conditions=triggered_conditions,
        hidden_ingredients=hidden_ingredients,
        suggested_complements=suggested_complements,
        analysis_text=analysis_text,
        tokens_used=tokens_used,
        idempotency_key=idempotency_key,
        synced_at=timezone.now() if idempotency_key is not None else None,
    )
