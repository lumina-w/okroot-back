# okroot-docs

Documentación oficial de OKroot (Lúmina W). Fuente de verdad: la rama indicada por repo (por defecto `dev`) de los repos listados en `docs-sync.config.yml`.

- Un archivo vigente por tipo, nombrado `<tipo>-YYYY-MM-DD.md` (fecha de la última actualización real).
- Se actualiza cada día (06:00 terracore, 06:20 okroot, 06:40 luminaw, America/Bogota) con `.github/workflows/docs-daily-sync.yml`, que llama al workflow reutilizable `lumina-w/agents/.github/workflows/docs-sync.yml@v4`.
- Config del proyecto: `docs-sync.config.yml`. Estado del último sync: `.docs-sync/state.json`. Último reporte: `.docs-sync/last-report.md`.
- `business-model` es protegido: el job nunca lo edita.
- Decisiones de la fundadora pendientes de implementar: `docs/decisions-*.md`. Lo mantiene una persona, no lo edita el sync.
- Los docs de toda la organización (`git-flow`, `secrets-organizacion`, `dev-agent`) viven en `lumina-w/luminaw-docs`.
- Qué corre solo y qué hace una persona (sync, dev agent, auto-merge, limpieza, promociones): `git-flow-*.md` en `lumina-w/luminaw-docs`, sección "Automatizaciones".

## Cómo funciona el sync

| Caso | Qué pasa | Costo |
|---|---|---|
| Sin commits nuevos en los repos fuente | No corre nada | Cero |
| Solo actualizaciones de dependencias | Changelog y estado por script, sin Claude | Cero tokens |
| Commits de código (diario, 06:00 COT) | Script arma `changelog` (desde `git log`) y `checkpoint` (desde `.claude/CHECKPOINT.md` de cada repo). Claude (`sonnet`, máx. 40 turnos) recibe el diff preparado y actualiza solo los docs afectados por los archivos que cambiaron | Bajo |
| Auditoría completa (domingos, primer sync de un repo o `force=true`) | Claude (`opus`, máx. 150 turnos) revisa todos los docs gestionados | Alto, una vez por semana |

Relación archivo cambiado → doc: modelos o migraciones → `data-model`; CSS, specs o `DESIGN.md` → `design`; dependencias, settings, workflows, `CLAUDE.md` → `context`; páginas, features, URLs, planes → `product`; deploy y CD → `rollback-main`; cualquier cambio de código → `status`; `feat`/`fix`/`refactor` → `roadmap`.
