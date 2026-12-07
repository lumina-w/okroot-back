# Checkpoint

## Current state

- Branch `chore/adopt-engineering-standards-v1-6-0`, PR into `dev` for issue #161 (adopt engineering-standards v1.6.0).
- `ruff check .`, `ruff format . --check`, `makemigrations --check --dry-run` clean; 581 tests passing.

## What this change did

- Recopied `.agents/agent-standard.md` from engineering-standards v1.6.0 (byte-identical to `docs/agent-standard.md`; v1.7.0 does not change it). It adds a table of contents, the "User interface" section (UI only from the product's library), Colombia time for human-facing dates, no parent-relative paths, the "no agent merges or arms auto-merge" rule, the "tell the person when a PR waits on them" rule and the `docs_toc.py --fix` step.
- `AGENTS.md` and `CLAUDE.md` now name `v1.6.0` as the source version of the copy (they still said `v0.16.1`).

## Pending

- Workflow refs are upgraded separately in PR #160.
- "User interface" section: does not apply in practice. This repo is an API only (CLAUDE.md forbids templates and HTML), and OKroot has no UI library yet.
- v1.7.0 (CONTRIBUTING.md "Branches and commits" section) is not adopted here; it is outside issue #161.
- Earlier pending items from issue #148 (owner secrets `AUTOMERGE_APP_PRIVATE_KEY` / `AUTOMERGE_APP_CLIENT_ID`, removal of `DEV_STANDARDS_DEPLOY_KEY` and `PROMOTE_TOKEN`, `update-behind-prs.yml`) are not tracked by this change; confirm their status separately.
- Phase 2 fridge matcher still planned.
