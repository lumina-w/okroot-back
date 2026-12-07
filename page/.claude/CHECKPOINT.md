# Checkpoint

## Current state

- Static Astro landing for OKRoot on the `dev -> stg -> main` flow; CI calls lumina-w/engineering-standards shared workflows (pinned at v0.36.0 on `dev`).
- Engineering-standards v1.0.0 adoption (issue #109) is split across two PRs:
  - #110 (`propagate-release.yml`): bumps workflow refs to v1.0.1 and adapts secrets (`PROMOTE_TOKEN` -> `AUTOMERGE_APP_PRIVATE_KEY` in `promote-dev-to-stg.yml`, `DEV_STANDARDS_DEPLOY_KEY` dropped from `commit-lint.yml` and `pr-title.yml`). Breaking, waits for owner review.
  - #111 (this change): recopies `.claude/shared-git-flow.md` from v1.0.0.

## What this change did

- `.claude/shared-git-flow.md` now matches `docs/claude-git-flow.md` of engineering-standards v1.0.0 (same at v1.0.1); header version bumped from v0.18.1 to v1.0.0.
- `npm run lint` and `npm run build` pass.

## Pending

- Owner reviews and merges #110 so steps 1 and 2 of #109 take effect.
- `RELEASE_APP_PRIVATE_KEY` does not apply (flow repo, no main-only release workflow).
- `.agents/agent-standard.md` is still the v0.16.1 copy; not in the scope of #109.
- Once every caller is on 1.0.0, the owner deletes `PROMOTE_TOKEN`, `BRANCH_PROTECTION_TOKEN` and this repo's `DEV_STANDARDS_DEPLOY_KEY` secret.
