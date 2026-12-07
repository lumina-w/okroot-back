# Checkpoint

## Current state

- Static Astro landing for OKRoot on the `dev -> stg -> main` flow; CI calls lumina-w/engineering-standards shared workflows, pinned at v1.4.0 on `dev` (PR #118, merged).
- `.claude/shared-git-flow.md` was recopied from engineering-standards v1.0.0 (#111).
- `.agents/agent-standard.md` is the byte-for-byte copy of `docs/agent-standard.md` at v1.4.0 (issue #119, this change).

## What this change did

- Recopied `.agents/agent-standard.md` from engineering-standards v1.4.0 (was the v0.16.1 copy). New rules picked up: table of contents, the per-kind file set, Colombia time for times written for people, no parent-relative paths, agents never merge or arm auto-merge, agents tell the person operating them when a PR waits on a person, `docs_toc.py --fix` after heading changes.
- Bumped the version reference to `v1.4.0` in `AGENTS.md` and `CLAUDE.md`.
- `npm run lint` and `npm run build` pass.

## Pending

- Earlier adoption steps not in the scope of #119 (v1.2.0: `docs` job with `shared-docs-check.yml` and TOCs via `docs_toc.py --fix`; v1.3.0: documentation file set, `SECURITY.md`, `LICENSE`, slimming `CLAUDE.md` to import `@AGENTS.md`) still need their own task if not tracked elsewhere.
- Once every caller is on 1.0.0+, the owner deletes `PROMOTE_TOKEN`, `BRANCH_PROTECTION_TOKEN` and this repo's `DEV_STANDARDS_DEPLOY_KEY` secret (carried over from #109).
