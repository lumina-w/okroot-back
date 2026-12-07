# Checkpoint

## Current state

- Static Astro landing for OKRoot on the `dev -> stg -> main` flow; CI calls lumina-w/engineering-standards shared workflows (workflow refs upgraded separately in PR #122).
- `.claude/shared-git-flow.md` was recopied from engineering-standards v1.0.0 (#111).
- `.agents/agent-standard.md` is the byte-for-byte copy of `docs/agent-standard.md` at v1.6.0 (issue #123, this change).

## What this change did

- Recopied `.agents/agent-standard.md` from engineering-standards v1.6.0 (was the v1.4.0 copy). The only new content is the "User interface" section: UI comes only from the product's UI library; a missing component is proposed as an issue in the library and never built in the product. Per the v1.6.0 changelog, OKroot has no library yet, so this repo keeps its existing components and proposes new ones as the first pieces of its own library.
- Bumped the version reference to `v1.6.0` in `AGENTS.md` and `CLAUDE.md`.
- `npm run lint` and `npm run build` pass.

## Pending

- v1.7.0 adoption (`CONTRIBUTING.md` "Branches and commits" section) needs its own task.
- Earlier adoption steps not in the scope of #119 or #123 (v1.2.0: `docs` job with `shared-docs-check.yml` and TOCs via `docs_toc.py --fix`; v1.3.0: documentation file set, `SECURITY.md`, `LICENSE`, slimming `CLAUDE.md` to import `@AGENTS.md`) still need their own task if not tracked elsewhere.
- Once every caller is on 1.0.0+, the owner deletes `PROMOTE_TOKEN`, `BRANCH_PROTECTION_TOKEN` and this repo's `DEV_STANDARDS_DEPLOY_KEY` secret (carried over from #109).
