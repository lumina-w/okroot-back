# Checkpoint

## Current state

- Branch `chore/adopt-engineering-standards-v1-9-0`, PR into `dev` for issue #168 (adopt engineering-standards v1.9.0).
- `ruff check .`, `ruff format . --check`, `makemigrations --check --dry-run` clean; 581 tests passing.

## What this change did

- Recopied `.agents/agent-standard.md` from engineering-standards v1.9.0 (`docs/agent-standard.md`, verified byte-identical with `cmp`). New rules: Colombia time in prose, no parent-relative paths, UI library rule, agents never arm auto-merge, `docs_toc.py` / `docs_check.py --enforce` before a PR.
- `CLAUDE.md` and `AGENTS.md`: the pinned version of the copy now reads `v1.9.0` (was `v0.16.1`).

## Pending

- Adoption step 1 (Renovate): already done before this issue. `renovate.json` extends the shared preset and keeps the Python image digest `customManager`; `.github/dependabot.yml` no longer exists.
- Adoption step 2 (docs check): not done. The repo has no `shared-docs-check.yml` caller, so there is no `enforce` input to flip, and `docs_check.py --enforce` could not be run by the CI agent (command not allowed in its sandbox). Needs a run of `python3 scripts/docs_check.py --enforce --metadata rules/repo-metadata.json --repo okroot-back`, fixes, then a caller workflow with `enforce: true` (and its check added to `ci.yml` / branch protection).
- Workflow refs to v1.9.0 land separately in PR #167.
- Not adopted yet: `update-behind-prs.yml` from v0.36.0 (outside this issue).
- Owner: `AUTOMERGE_APP_PRIVATE_KEY` secret and `AUTOMERGE_APP_CLIENT_ID` variable; delete `DEV_STANDARDS_DEPLOY_KEY` and `PROMOTE_TOKEN` (carried over from #148).
- Phase 2 fridge matcher still planned.
