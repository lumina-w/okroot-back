import re

import anthropic
from django.conf import settings

from .models import ScanEntry


def build_system_prompt(user) -> str:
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
            "Si alguno aparece: VEREDICTO debe ser 'caution' o 'no'."
        )
    if user.is_diabetica:
        conditions.append(
            "DIABETES: El usuario ES DIABÉTICO. Detectá con especial atención: azúcares añadidos "
            "en todas sus formas (dextrosa, fructosa, jarabe de maíz, maltosa, glucosa, sacarosa, "
            "miel, agave), carbohidratos refinados, harinas blancas, almidones de alto índice "
            "glucémico. Si el contenido de azúcares totales supera 5g por porción: VEREDICTO "
            "'caution' o 'no'."
        )
    if user.is_lactosa:
        conditions.append(
            "INTOLERANCIA A LA LACTOSA: Detectá con especial atención: suero de leche, caseína, "
            "lactoalbúmina, lactoglobulina, crema, mantequilla, sólidos de leche, leche en polvo, "
            "nata. Si alguno aparece: VEREDICTO debe ser 'caution' o 'no'. "
            "Solo aceptar 'deslactosado' o 'libre de lactosa' como seguro."
        )

    if conditions:
        lines.append("CONDICIONES DEL USUARIO:")
        for c in conditions:
            lines.append(f"- {c}")
        lines.append("")

    lines += [
        "Respondé SIEMPRE con este formato exacto:",
        "NOMBRE: [nombre del producto tal como aparece en la etiqueta]",
        "VEREDICTO: [ok / caution / no / unknown]",
        "ANÁLISIS:",
        "[2 a 4 párrafos: ingredientes revisados, hallazgos, razón del veredicto. "
        "Nombrá los ingredientes sospechosos explícitamente. "
        "Hablá como una amiga que sabe de nutrición, sin alarmismo médico.]",
        "",
        "Reglas estrictas:",
        "- ok = apto sin restricciones relevantes para las condiciones del usuario.",
        "- caution = consumir con moderación o precaución.",
        "- no = no apto para las condiciones del usuario.",
        "- unknown = no podés determinarlo (imagen ilegible, no es etiqueta nutricional).",
        "- Si la imagen NO es una etiqueta nutricional: VEREDICTO unknown e indicá que no podés analizar.",
        "- Si la imagen es ilegible o de baja calidad: indicá que se necesita una foto más clara.",
        "- Nunca recomendés ni descartés por precio, marca o apariencia visual.",
        "- Siempre verificá: ingredientes ultraprocesados, conservantes artificiales (BHA, BHT, TBHQ), "
        "endulzantes artificiales (aspartamo, acesulfame-K, sucralosa).",
    ]

    return "\n".join(lines)


def analyze_scan_image(*, user, image_base64: str, media_type: str = "image/jpeg") -> ScanEntry:
    """
    Calls the Anthropic API to analyze a food label image and persists the result.
    Returns the created ScanEntry. Raises Exception on API failure.
    """
    system_prompt = build_system_prompt(user)

    try:
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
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
        raise Exception(f"Error al comunicarse con el servicio de análisis: {exc}") from exc

    raw_text = response.content[0].text

    product_name = "Desconocido"
    verdict = ScanEntry.VERDICT_UNKNOWN
    analysis_text = raw_text

    for line in raw_text.splitlines():
        stripped = line.strip()
        m = re.match(r"^NOMBRE:\s*(.+)$", stripped)
        if m:
            product_name = m.group(1).strip()
            continue
        m = re.match(r"^VEREDICTO:\s*(\w+)$", stripped)
        if m:
            candidate = m.group(1).strip().lower()
            if candidate in (ScanEntry.VERDICT_OK, ScanEntry.VERDICT_CAUTION, ScanEntry.VERDICT_NO, ScanEntry.VERDICT_UNKNOWN):
                verdict = candidate
            continue

    return ScanEntry.objects.create(
        user=user,
        product_name=product_name,
        verdict=verdict,
        analysis_text=analysis_text,
    )
