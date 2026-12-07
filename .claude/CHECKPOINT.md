# Checkpoint

## Current state

- Branch `docs/adopt-engineering-standards-v1-7-0`, PR into `dev` for issue #164 (adopt engineering-standards v1.7.0).
- `ruff check .`, `ruff format . --check`, `makemigrations --check --dry-run` clean; 581 tests passing.

## What this change did

- Added `CONTRIBUTING.md` (the repo had none) from `templates/docs/CONTRIBUTING.md` of engineering-standards v1.7.0. The "Branches and commits" section is copied unchanged; Setup, Making a change, Checks and Review are filled in for this repo (base `dev`, the four `ci.yml` gate checks, no CODEOWNERS yet).
- The table of contents was written by hand to match the headings; `docs_toc.py --fix` could not be run by the dev agent.

## Pending

- Run `docs_toc.py CONTRIBUTING.md` once to confirm the table of contents (expected no change).
- `docs / toc` check from the template is not listed: this repo has no docs TOC workflow yet.
- Workflow refs to v1.7.0 are upgraded separately in PR #163.
- Owner: make sure the `AUTOMERGE_APP_PRIVATE_KEY` secret (and the `AUTOMERGE_APP_CLIENT_ID` variable) reach this repo; then delete `DEV_STANDARDS_DEPLOY_KEY` and `PROMOTE_TOKEN` (from #148).
- Not adopted yet: `update-behind-prs.yml` from v0.36.0.
- Phase 2 fridge matcher still planned.
