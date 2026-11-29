# Reporte docs-sync OKroot: 2026-11-29 (full)

Sin commits nuevos desde el sync del 2026-11-28. Auditoría completa de los seis docs contra `dev` de los tres repos.

## Docs

| Doc | Resultado |
|---|---|
| status | Actualizado (`status-2026-11-29.md`) |
| design | Actualizado (`design-2026-11-29.md`) |
| roadmap | Actualizado (`roadmap-2026-11-29.md`) |
| context | Sin cambios (verificado: stack, compose, cron, workflows, runners, `dev-standards-ref` v0.6.0, git flow v0.6.2) |
| data-model | Sin cambios (16 modelos, migraciones, constantes de pagos, Dexie v5) |
| product | Sin cambios (rutas de API, planes, landing) |

## Desincronizaciones

| Doc | Qué decía | Qué dice el repo | Acción |
|---|---|---|---|
| status | Tests: `CLAUDE.md` back y docs del front "No verificado" | `CLAUDE.md` back 553; front `README.md` 205/33, `CHECKPOINT.md` 304/54 (contados: 313/64) | Corregido |
| status | #2: back y app "USD 4.99 (o ARS 4999)" | Solo USD 4.99 por Stripe; no hay precio ARS | Corregido |
| status | #15 y #19 con líneas `README.md:75-76` y `:77-100` | Líneas 81-82 y 83-106 | Corregido |
| design | Radios de `DESIGN-SYSTEM.md`: "No verificado" | §4 sigue con 12/20/24/28; `globals.css` usa 16 | Corregido, nuevo hallazgo #21 |
| roadmap | `ErrorBoundary.tsx:23` | TODO en la línea 24 | Corregido; se suma el pendiente de actualizar `DESIGN-SYSTEM.md` §3 y §4 |

## Inconsistencias en los repos (solo reportar)

- `okroot-front/docs/DESIGN-SYSTEM.md`: §3 (línea 92) dice que se conservan los alias legados, y §11 paso 7 dice que ya se quitaron; §4 tiene radios que no coinciden con `globals.css` (status #21).
- `okroot-back/README.md:292`: dice "both payment providers are mocked", pero solo queda Stripe (status #22).
- Los conteos de tests en `README.md`/`CLAUDE.md` del back y en `README.md`/`CHECKPOINT.md` del front están desactualizados (status #16).
- Siguen abiertos: macros `kcal` vs `calories` (#1), precio Pro (#2), docstring de `scans_used` (#9), voseo en el back (#10), `okroot-back/CLAUDE.md` titulado "Root Backend" (#17), `leads.sql` desfasado (#19), `GET /api/recipes/public/` inexistente (#20).
- `business-model` (protegido) no existe en este repo, así que no pude compararlo.

## Dudas para la usuaria

- ¿El precio Pro oficial es USD 4.99 mensual (back y app) o COP 59.900 / 449.000 (landing)?
- ¿Ya están configurados el runner `okroot-vps` y las variables `DEPLOY_ENABLED_*`? Desde el código no se puede verificar.

*Sincronizado: 2026-11-29 | Commits revisados: okroot-back a4d0070, okroot-front 28918c7, okroot-page 6e567d2*

## Generado por script

- Modo: full
- Docs asignados a Claude: context, status, roadmap, data-model, product, design
- Docs generados por script: ninguno
