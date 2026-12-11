# Roadmap

Pending work on this repository. Each item says what is missing and who it depends on; a closed item is deleted (its history stays in git and the pull requests).

## Contents

<!-- toc -->
- [Product](#product)
- [Product work](#product-work)
- [Deploy runner](#deploy-runner)
- [Monorepo migration](#monorepo-migration)
  - [Preconditions](#preconditions)
  - [Inventory (2026-12-11)](#inventory-2026-12-11)
  - [Steps](#steps)
- [Engineering standards adoption (audit 2026-12-07)](#engineering-standards-adoption-audit-2026-12-07)
  - [Repo settings and metadata](#repo-settings-and-metadata)
  - [1. Agent and git flow text](#1-agent-and-git-flow-text)
  - [2. Enforcement layers](#2-enforcement-layers)
  - [3. Path standard](#3-path-standard)
  - [4. Pull request flow into `dev`](#4-pull-request-flow-into-dev)
  - [5. Promotion and release](#5-promotion-and-release)
  - [6. Delivery](#6-delivery)
  - [8. AI agents](#8-ai-agents)
  - [10. Environment and API reference](#10-environment-and-api-reference)
  - [Documentation standard](#documentation-standard)
  - [Security testing](#security-testing)
<!-- tocstop -->

## Product

Product-wide items: owner decisions and business work that span the OKroot repositories. The founder's decisions are kept in `luminaw-os-back`, `docs/products/okroot/`.

- [ ] **Single Pro price across back, app and landing**: decide currency and an annual plan. Today only USD 4.99 monthly through Stripe exists, in this API and in the app. Touches okroot-back, okroot-front and okroot-page. Depends on: the owner (decision D2, status #2).
- [ ] **Activate the deploy**: the `okroot-vps` runner, the `DEPLOY_ENABLED_STG`/`DEPLOY_ENABLED_PROD` variables and the other repository variables, secrets and DNS (`.github/workflows/cd-production.yml`, `docs/DEPLOYMENT.md`). Phase 3 is done in code, but the VPS activation is not verified. Also in okroot-front. Depends on: the owner.

## Product work

- [ ] **Phase 2: "what is in my fridge" matcher**: no code yet (the placeholder tests were removed in `08b010d`). Source: `CLAUDE.md` phase table.
- [ ] **Align the scanner macro keys with the app** (`kcal` vs `calories`): the app assumes the `ScanMacros` field names. Also in okroot-front. Source: status #1.
- [ ] **Single source for recipes**: make the curated catalog in `apps/recipes` (managed from Django Admin and `seed_data.py`) the only source and expose a public read-only endpoint, `GET /api/recipes/public/` (it does not exist yet), that okroot-page consumes at build time. Also in okroot-page. Source: `README.md`, status #20.
  - Every recipe stays free of gluten, lactose and added sugar.
  - The app filters recipes by the user's conditions (`is_celiaca`, `is_diabetica`, `is_lactosa`); the landing groups them by type only, without filtering by condition.
  - `RecipeAdmin` (`/admin/recipes/recipe/`): a line-by-line editor for `ingredients` and `steps` instead of raw JSON, and an importer from JSON/Markdown.
- [ ] **Revalidate the scanner prompt** with `claude-sonnet-5-5` and switch it to the informal "tú" form. Source: `docs/AUDIT-2026-05-24.md`, status #10.
- [ ] **Optional: Redis throttling and cache** if traffic grows. Source: `docs/AUDIT-2026-05-24.md`.

## Deploy runner

- [ ] **Re-register the `okroot-vps` deploy runner** with `register-deploy-runner.sh --reconfigure` (user `okroot-runner`, directory `/opt/actions-runner/okroot-deploy`). Depends on: the owner.
- [ ] **Replace the old `/root/register-deploy-runner.sh` on the VPS** with the engineering-standards copy. Depends on: the owner (root SSH is closed).

## Monorepo migration

OKroot is the pilot of the product monorepo ([monorepo standard](https://github.com/lumina-w/engineering-standards/blob/main/docs/engineering-standard/monorepo-standard.md), engineering-standards v3.1.0). This repository becomes `lumina-w/okroot`: the Django project moves to `api/`, the deploy files to `deploy/`, and okroot-front, okroot-page and okroot-docs are imported as `web/`, `page/` and `docs/`, with a new `ui/` library.

### Preconditions

- [ ] **Promote everything to production** in okroot-back, okroot-front, okroot-page and okroot-docs: `dev == stg == main` and no open pull request in each, verified in production. On 2026-12-11 `stg` was ahead of `main` in all four and there were 17, 13, 7 and 5 open pull requests. Depends on: the owner.
- [ ] **Merge or drop local work** of the four repositories (worktrees, branches, stashes). Today this repository has the `feature/internal-commercial-api` worktree (pull request #219 open).
- [ ] **Internal documentation leaves `docs/`** (`API.md`, `AUDIT-2026-05-24.md`, `DEPLOYMENT.md`, `roadmap.md`), so that `docs/` holds only the public site. The standard sends it to `internal/` of the Lúmina W monorepo, which does not exist yet. Depends on: the owner (destination until then).

### Inventory (2026-12-11)

Read from the workflows on `dev`; secret values, variables and branch protection are not readable with the agent token.

- **Secrets in workflows**: `AUTOMERGE_APP_PRIVATE_KEY`, `CLAUDE_CODE_OAUTH_TOKEN`, `GITLEAKS_LICENSE` in all four; `OKROOT_BACK_DISPATCH_TOKEN` in okroot-front only, and it goes away with the unified CD.
- **Variables**: this repository reads `OKROOT_REPO_PATH_*`, `OKROOT_ENV_FILE_*`, `COMPOSE_PROJECT_NAME_*` and `DEPLOY_ENABLED_*`; okroot-front reads `VITE_API_BASE_URL_*`, `VITE_GOOGLE_CLIENT_ID_*` and its own `DEPLOY_ENABLED_*`. **Name collision**: `DEPLOY_ENABLED_STG` and `DEPLOY_ENABLED_PROD` exist in both repositories; the owner checks that the values match before the import, or they are renamed per component.
- **Environments**: `staging` and `production` here and in okroot-front; `Preview` and `Production` (Vercel) in okroot-page; none in okroot-docs.
- **Rulesets**: this repository has two branch rulesets, `Bracnh` (active) and `Branch` (disabled), both with only deletion and non-fast-forward rules; okroot-front and okroot-page have `Branch`. No ruleset requires checks; if branch protection does (not readable with the agent token), the owner switches it to `gate` right before the restructure merges.
- **Images**: `cd-production.yml` publishes `ghcr.io/${{ github.repository }}`, so the rename alone would change the image name, and `docker-compose.prod.yml` pins `ghcr.io/lumina-w/okroot-back` and `ghcr.io/lumina-w/okroot-front`. The restructure sets explicit `okroot-api` and `okroot-web` names.
- **Deploy**: runner `okroot-vps`; okroot-front triggers `deploy-on-dispatch.yml` here with a `repository_dispatch`; both go away with the unified `cd.yml`.
- **Toolchain**: this repository is on `uv` with `[project] version` `0.0.0`; okroot-front is on pnpm 9.12.0 and Node 20, okroot-page on npm and Node 22; okroot-docs is Markdown only.
- **References to the repository names** outside OKroot: lumina-w/agents (`README.md`, `AGENTS.md`, `ROADMAP.md`), engineering-standards (`rules/environments.json`, `rules/repo-metadata.json`, `.github/repo-sync.config.yml`, `docs/claude-git-flow.md`, `docs/shared-workflows.md`, the internal product integration docs, two shared workflows and the contract tests), lumina-w/.github `AGENTS.md`, and the `.claude/shared-git-flow.md` copies. They are updated once, after the rename.

### Steps

- [ ] **Toolchain of the repositories to import**: Node 24 and pnpm 11 in okroot-front and okroot-page.
- [ ] **Restructure this repository** in one pull request: `git mv` to `api/` and `deploy/`, a `ci.yml` with `gate`, the unified `cd.yml`, the release flow with `api-v*` tags. Depends on: the preconditions, and the owner switching the required check to `gate`.
- [ ] **Rename** to `lumina-w/okroot`, then update the references above. Depends on: the owner.
- [ ] **Workspace root**, **import `web/`**, **create `ui/`**, **import `page/` and `docs/`**, **retire** the imported repositories, as the standard describes.

## Engineering standards adoption (audit 2026-12-07)

Read-only audit against engineering-standards v1.14.1, taken on 2026-12-08 (UTC) and rechecked on 2026-12-09 against `dev`. Each item is a gap to close, normally through issue #181 `Adopt engineering-standards`. Branch protection details (reviews, admins, push allowlist) could not be read and are not listed.

### Repo settings and metadata

- [ ] **Website**: `homepage: https://app.okroot.co/api` matches `repo-metadata.json`, but drift issue lumina-w/engineering-standards#58 reports it "does not respond". Publish the API at that URL.
- [ ] **License (GitHub detection)**: `other/NOASSERTION`; see the LICENSE item below.
- [ ] **Stale ruleset**: `16298240` "Bracnh" (active, `include: []`, deletion + non_fast_forward) targets nothing. Remove it.
- [ ] **Leftover branches without an open PR**: `chore/github-hosted-runners`, `docs/recopy-git-flow-v0-19-4`, `fix/ruff-format-dev` (plus `chore/adopt-engineering-standards-v1-6-0` and `-v1-9-0` behind stale PRs #162 and #170). Close or delete.

### 1. Agent and git flow text

- [ ] **`AGENTS.md` follows the template sections**: today "Lúmina W agent standard (mandatory) / What this project is / Stack / Apps and their state / Commands / Architectural rules / Files NOT to touch / Prohibited patterns / Conventions reminder / When you're done"; Project, Commands table, Architecture map, Testing, Constraints and Related repositories are missing. Rewrite from `templates/agents/AGENTS.md`.
- [ ] **`CLAUDE.md` imports `@AGENTS.md`**: it imports only `@.agents/agent-standard.md` (line 5) and `@.claude/shared-git-flow.md` (line 288). Add the import.
- [ ] **`CLAUDE.md` limited to Critical / Claude Code**: 396 lines of project docs (Stack, Settings, Payments, Phase status...). Move the content to `AGENTS.md` and `docs/`.
- [ ] **No em-dash**: 181 em-dashes in 39 tracked files on `dev` (2026-12-09), e.g. `CLAUDE.md` line 1. Replace them.

### 2. Enforcement layers

- [ ] **Layer 1 git hooks**: no root `package.json`; `.devcontainer/` has only `compose.yml` and `devcontainer.json`, no `install-standards.sh` and no `postCreateCommand`. Add `templates/devcontainer/install-standards.sh`.
- [ ] **Layer 3 required checks on `dev`**: at the audit, the live `dev` contexts lacked `audit / pip-audit`, `audit / bandit` and `analyze / analyze` from `flow.json` `required_checks.dev`, although the callers (`security.yml`, `codeql.yml`) are on `dev`. Run repo-sync for the repository.

### 3. Path standard

- [ ] **`shared-no-parent-paths.yml` on every PR**: no `paths.yml` caller on `dev`; it is only on open PR #192 `refactor/adopt-path-standard`. Merge #192.
- [ ] **Ruff bans relative imports (`TID252`)**: `pyproject.toml` `[tool.ruff.lint] select` has no `TID`; 65 relative imports at the audit (`from .models import ...`, `apps/users/serializers.py` line 13).

### 4. Pull request flow into `dev`

- [ ] **`validate-pr-base` caller**: its `types` lack `auto_merge_enabled` (line 7). Add it.
- [ ] **Product CI `ci / gate`**: `ci.yml` is a local copy (jobs `Lint (ruff)`, `Check migrations`, `Tests`, `Build production image` plus the local reusable `product-ci.yml` gate) instead of calling `shared-ci-django.yml`. Replace it with the shared caller (`test-image-target: dev`).
- [ ] **`gitleaks` on every PR and push**: it runs only inside `ci.yml`, on `pull_request`. Add a push trigger.
- [ ] **Claude Code Review skips bots and passes on human PRs**: it fails on every PR the automerge App touched (human PR `docs/product-catalog-roadmap`, run `47956477841`, "non-human actor: lumina-w-automerge"; agent PR #192; promotion PR #191). Fix in `lumina-w/agents` (allowed bots) or the caller.

### 5. Promotion and release

- [ ] **Promotion actually merges**: the last runs failed (`47946935919`, `48169795933` on 2026-12-08: "Not every check is green", Claude Code Review); PR #191 is open since 2026-12-07. Unblock the review check.
- [ ] **Release flow** (`release.yml` calling `shared-release-flow.yml`, rc on `stg`, final on `main`): no `release.yml`, no tags or releases. Add the caller (adoption v1.12.0).
- [ ] **`images` job (`shared-release-image-tags.yml`)**: missing (adoption v1.13.0); the repository publishes `ghcr.io/lumina-w/okroot-back`.
- [ ] **`stg`/`main` workflows current**: `stg` pins `engineering-standards@v0.26.0`, `main` pins `lumina-w/agents/...@v4`.

### 6. Delivery

- [ ] **CD through `shared-cd-docker-publish.yml`**: the build, Trivy (`CRITICAL,HIGH` with `.trivyignore`), push by digest and deploy work (stg run `47687099080`), but as a local copy in `cd-production.yml`.
- [ ] **Health endpoint**: `/api/health/` (`config/urls.py` line 26); the standard path is `/api/v1/health`.
- [ ] **CD does not rerun tests**: the `verify` job in `cd-production.yml` reruns lint, migrations and tests (inside the dev image) on every `stg`/`main` push.

### 8. AI agents

- [ ] **Adoption issue processed**: #181 has 7 sections pending; agent run `47930372180` ended without a PR. Stale agent PRs #162 and #170 are still open.

### 10. Environment and API reference

- [ ] **Registry hostnames**: `.env.example` has `ALLOWED_HOSTS=localhost,127.0.0.1` and `DATABASE_URL=...@localhost:5432`; the standard is `api.okroot.localhost` and `db.okroot.localhost:55420`, never bare localhost.
- [ ] **API under `/api/v1`**: routes are `api/auth/`, `api/scanner/`... (`config/urls.py`); the registry's production URL is `https://app.okroot.co/api/v1`.
- [ ] **`openapi.yaml` committed, drift check, oasdiff**: the committed file is `schema.yml`, served at `/api/schema/` (not `/api/v1/schema/`); no CI regeneration and no oasdiff.
- [ ] **`.env.example` documented**: docs_check reports 9 undocumented keys (`ACCESS_TOKEN_LIFETIME`, `POSTGRES_*`, `OKROOT_EDGE_*`...).

### Documentation standard

- [ ] **README title and description**: it must open with `# OKroot Backend` and repeat the GitHub description.
- [ ] **README sections**: badges, Environments, Documentation and Security are missing.
- [ ] **`SECURITY.md`**: missing.
- [ ] **`LICENSE` from `templates/docs/licenses/PROPRIETARY`**: custom text "Root API Proprietary License", holder "Lúmina W S.A.S.".
- [ ] **`CHANGELOG.md`**: missing (required for a backend repository).
- [ ] **`docs/architecture.md`, `docs/runbooks/`**: missing.
- [ ] **Tables of contents**: missing in `README.md`, `CLAUDE.md`, `AGENTS.md`, `docs/DEPLOYMENT.md`, `docs/AUDIT-2026-05-24.md`, `docs/API.md`, `.claude/CHECKPOINT.md`.
- [ ] **`shared-docs-check.yml` caller**: none.

### Security testing

- [ ] **gitleaks on PR and push**: PR only (see section 4).
- [ ] **DAST**: baseline after the `stg` deploy and a full weekly scan on `stg`, signed in: no `shared-dast-zap.yml` caller and no `DAST_AUTH_*`.
