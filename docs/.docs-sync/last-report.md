# Reporte de sync 2026-11-10 (incremental)

## Docs
| Doc | Resultado |
|---|---|
| context | Actualizado, renombrado a `context-2026-11-10.md` |
| status | Actualizado, renombrado a `status-2026-11-10.md` |

## Desincronizaciones
| Doc | Qué decía | Qué dice el repo | Acción |
|---|---|---|---|
| context | Flujo git compartido sin versión | `shared-git-flow.md` v0.6.2, once repos (antes v0.4.0, ocho) | Agregado |
| context | `public.leads` sin cambios | README de page: migración `wavival_quote_leads` aplicada el 2026-11-08 | Nota agregada |
| status | HEAD back d7cc29f, front 392f1db, page f19c377 | e204f97, f919380, e3524ad (139, 121, 61 commits) | Tabla actualizada |
| status | Sin hallazgo sobre `leads.sql` | Pendiente en README de page | Hallazgo #19 |

## Inconsistencias en los repos (solo reportar)
- Los workflows `commit-lint.yml` y `pr-title.yml` siguen en `dev-standards-ref: v0.6.0` mientras el texto de flujo git es v0.6.2.
- El pendiente de `leads.sql` afecta también a terracore-page y luminaw-page, que no están en las fuentes de este sync.

## Dudas para la usuaria
- Ninguna.

## Generado por script

- Modo: incremental
- Docs asignados a Claude: context, status
- Docs generados por script: changelog-2026-11-10.md
