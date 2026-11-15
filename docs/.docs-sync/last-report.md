# Reporte docs-sync OKroot: 2026-11-15 (full)

Sin commits nuevos desde el sync del 2026-11-10. Auditoría completa contra `dev` de los tres repos (back `e204f97`, front `f919380`, page `e3524ad`).

## Docs

| Doc | Resultado |
|---|---|
| context | Sin cambios (`context-2026-11-10.md`) |
| status | Sin cambios (`status-2026-11-10.md`): conteos verificados (139/121/61 commits, 15 modelos, 505 tests back en 34 archivos, 54 archivos y unas 279 pruebas front, 25 rutas, 11 páginas + 16 recetas); hallazgos #1, #2, #9 a #19 siguen abiertos |
| roadmap | Actualizado a `roadmap-2026-11-15.md` |
| data-model | Actualizado a `data-model-2026-11-15.md` |
| design | Actualizado a `design-2026-11-15.md` |
| product | Sin cambios (`product-2026-10-25.md`) |

## Desincronizaciones

| Doc | Qué decía | Qué dice el repo | Acción |
|---|---|---|---|
| data-model | `public.leads` solo según `supabase/leads.sql` (product de tres valores, único `(product, email)`) | `okroot-page/README.md`: el 2026-11-08 se aplicó `wavival_quote_leads` (valor `wavival`, índice único parcial, 12 columnas y 2 índices nuevos) | Agregada sección con el esquema real; la base: No verificado |
| roadmap | Sin pendiente de `leads.sql` | `README.md` de page lo lista como pendiente (`8df0ebd`) | Agregado a Pendiente |
| design | Radios legados "sm a xl" | `globals.css` también define `--radius-2xl: 20px` | Corregido |

## Inconsistencias en los repos (solo reportar)

- `okroot-page/supabase/leads.sql` no refleja el esquema real (status #19).
- Conteo de tests desactualizado: `okroot-back/CLAUDE.md` dice 503 (línea 109) y 494 (línea 261), hay 505; `okroot-front/README.md` dice 205 en 33 archivos y `.claude/CHECKPOINT.md` 304 en 54.
- Docstring de `Subscription.scans_used` dice "never decremented" (`apps/payments/models.py:53-55`).
- `okroot-back/CLAUDE.md` sigue titulado "Root Backend"; prompt del escáner en voseo (`apps/scanner/services.py:146-148`).
- Precio Pro distinto entre back/app (USD 4.99, ARS 4999) y landing (COP 59.900 / mes, COP 449.000 / año).
- `business-model` (protegido) no existe en este repo de docs; no se pudo contrastar.

## Dudas para la usuaria

- ¿Se confirma en Supabase que la migración `wavival_quote_leads` está aplicada?
- ¿Está activo `DEPLOY_ENABLED` y el VPS sirve `stg.okroot.co` y `app.okroot.co`?

## Generado por script

- Modo: full
- Docs asignados a Claude: context, status, roadmap, data-model, product, design
- Docs generados por script: ninguno
