# Reporte de sync incremental 2026-11-28

## Docs
| Doc | Resultado |
|---|---|
| context | Actualizado (`context-2026-11-28.md`): Apple, Stripe único, app nativa, deploy en runner del VPS, modelo del escáner, cron de purga |
| status | Actualizado: HEADs, conteos, trabajo reciente, hallazgos nuevos (#20) y resueltos (#11, #18) |
| roadmap | Actualizado: hechos recientes y pendientes nuevos |
| data-model | Actualizado: `SocialAccount`, campos de `User` y `ScanEntry`, migraciones, Stripe único |
| product | Actualizado: auth, borrado de cuenta, escáner, pagos, app nativa, plan de recetas |
| design | Actualizado: diseño atómico de `shared/ui`, radios, alias legados eliminados |
| business-model | Protegido, no existe en este repo; no se tocó |

## Desincronizaciones
| Doc | Qué decía | Qué dice el repo | Acción |
|---|---|---|---|
| context | Stripe + MercadoPago; deploy por SSH con `DEPLOY_ENABLED` | Solo Stripe; deploy en runner `okroot-vps` con `DEPLOY_ENABLED_STG/PROD` | Corregido |
| status #11 | Modelo `claude-sonnet-4-20250514` | `SCAN_MODEL = "claude-sonnet-5-5"` | Marcado resuelto |
| status #18 | `appleboy/ssh-action@master` | Ya no hay salto SSH | Marcado resuelto |
| data-model | 15 modelos; `PRO_PRICE_ARS` | 16 modelos; `PRO_PRICE_ARS` eliminado | Corregido |
| design | Alias legados en `globals.css`; radios 12/20/24/28 | Alias eliminados; radios 16 | Corregido |

## Inconsistencias en los repos (solo reportar)
- Macros: el back guarda `kcal`, el front lee `calories` (sigue abierto, status #1). El README del front aún dice que los nombres son supuestos.
- `okroot-page/README.md` propone `GET /api/recipes/public/`, que no existe en `okroot-back/apps/recipes/urls.py`.
- Voseo en el back (prompt del escáner y email de vencimiento); `okroot-back/CLAUDE.md` sigue titulado "Root Backend".
- Conteos de tests: README del back dice 553, se cuentan 566 funciones `test_`.
- Docstring de `Subscription.scans_used` ("nunca se decrementa") contradice `refund_scan_quota`.

## Dudas para la usuaria
- No verificado: si el runner `okroot-vps` y las variables `DEPLOY_ENABLED_*` ya están configurados, y si el VPS sirve tráfico.
- No verificado: estado de `stg` y `main` (el clon solo trae `dev`).
- Decisión de precios (COP, plan anual) sigue sin reflejarse en back ni app.
- No leí línea por línea `okroot-front/docs/DESIGN-SYSTEM.md` tras el cambio de radios; conviene confirmar si otras secciones quedaron con valores viejos.

## Generado por script

- Modo: incremental
- Docs asignados a Claude: context, status, roadmap, data-model, product, design
- Docs generados por script: changelog-2026-11-28.md
