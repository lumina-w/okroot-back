# Checkpoint

## Current state

- Branch `chore/adopt-engineering-standards-v1-0-0`, PR into `dev` for issue #148 (adopt engineering-standards v1.0.0).
- `make lint`, `ruff format . --check`, `makemigrations --check --dry-run` clean; 581 tests passing.

## What this change did

- Recopied `.claude/shared-git-flow.md` from engineering-standards v1.0.0 (`docs/claude-git-flow.md`, identical in v1.0.1). It now describes the `lumina-w-automerge` App instead of `PROMOTE_TOKEN`.
- `docs/DEPLOYMENT.md`: dropped `DEV_STANDARDS_DEPLOY_KEY` (unused since 0.27.0, undeclared in 1.0.0) and documented `AUTOMERGE_APP_PRIVATE_KEY`.

## Pending

- Adoption steps 1 and 2 (caller secrets) are done in PR #149 (`propagate-release.yml`, refs to v1.0.1), which must merge for the workflows to match the recopied docs. They cannot land apart from the ref bump: v0.36.0 promotion still needs `PROMOTE_TOKEN`.
- `shared-release-main-only.yml` / `RELEASE_APP_PRIVATE_KEY`: does not apply (flow repo with `dev`).
- Owner: make sure the `AUTOMERGE_APP_PRIVATE_KEY` secret (and the `AUTOMERGE_APP_CLIENT_ID` variable) reach this repo; then delete `DEV_STANDARDS_DEPLOY_KEY` and `PROMOTE_TOKEN`.
- Not adopted yet: `update-behind-prs.yml` from v0.36.0 (outside this issue).
- Phase 2 fridge matcher still planned.
