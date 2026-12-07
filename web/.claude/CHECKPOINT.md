# Checkpoint

## Current state
- Branch `chore/adopt-engineering-standards-v1-0-0`, based on `dev` at 3820fbf (engineering-standards v0.36.0, #140).
- UI runs on OKroot design system v2.0 (`docs/DESIGN-SYSTEM.md`).
- Four gates green locally: typecheck, lint, test (64 files, 337 tests), build.

## What this change did (issue #143)
- Recopied `.claude/shared-git-flow.md` byte-for-byte from `docs/claude-git-flow.md` of
  `lumina-w/engineering-standards` v1.0.0 (identical in v1.0.1). It now describes the
  `lumina-w-automerge` and `lumina-w-release` GitHub Apps instead of `PROMOTE_TOKEN`, and drops the
  old local "Canonical source" header comment that the canonical file does not carry.
- Workflow secret changes (adoption steps 1 and 2) are not in this change: PR #144
  (`ci(ci): use engineering-standards v1.0.1`) already drops `DEV_STANDARDS_DEPLOY_KEY` from
  `commit-lint.yml` and `pr-title.yml` and replaces `PROMOTE_TOKEN` with `AUTOMERGE_APP_PRIVATE_KEY`
  in `promote-dev-to-stg.yml`. `automerge-dev.yml` uses `secrets: inherit`, so it needs no edit.
  `shared-release-main-only.yml` is not used here (flow repo, not main-only).

## Pending
- Merge PR #144 (breaking upgrade, waits for owner review); until then the callers still pass the
  removed secrets to the v0.36.0 workflows, which is fine.
- Owner: make sure the `AUTOMERGE_APP_PRIVATE_KEY` secret is available to this repo.
- Previous pending items (issue #60): visual check of bottom nav on a real device; confirm with product
  that the nav stays hidden on onboarding and auth screens.
