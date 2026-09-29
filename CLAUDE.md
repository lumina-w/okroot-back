# CLAUDE.md — Root Backend

## What this project is

Root is a nutrition PWA backend built with Django + DRF + PostgreSQL.
Target users: people with celiac disease, diabetes, and/or lactose intolerance.
This repo is the API only. Frontend lives in `lumina-w/okroot-front` (React + Vite).

## Owner

Valentina Ramírez — Founder & CEO, Lúmina W S.A.S.
GitHub: wavival
The codebase is proprietary (see `LICENSE`); not open source.

## Stack

- Python 3.12
- Django 5.1 + Django REST Framework 3.15
- PostgreSQL (SQLite fallback in dev)
- SimpleJWT for authentication
- Anthropic API for AI-powered label scanning
- Cloudinary for image storage
- Stripe + MercadoPago for subscription payments
- Docker, GHCR, Nginx and Hostinger for production deployment

## Project structure

All apps live inside `apps/`. Never create apps at the root level.

```
apps/
├── users/      # Auth + profile + onboarding + TDEE + triggers     — implemented
├── scanner/    # Food label scanning via Anthropic + monthly quota — implemented
├── diary/      # Daily food log + macros + health log              — implemented
├── recipes/    # Curated recipe library + favorites + shopping     — implemented
├── insights/   # Weekly summary, streak, glycemic, water           — implemented
├── market/     # Weekly market from a base-food catalog            — implemented
├── payments/   # Subscriptions + Stripe/MercadoPago + webhooks     — implemented
└── sync/       # Offline-first batch sync + idempotency log         — implemented
```

## Settings structure

- `config/settings/base.py` — shared settings
- `config/settings/development.py` — dev overrides (DEBUG=True, SQLite fallback, throttles off)
- `config/settings/production.py` — prod overrides (strict, HSTS, proxy SSL header, DB cache, secure cookies)
- Default: `DJANGO_SETTINGS_MODULE=config.settings.development`

## Project conventions

### Django app layout

Every app in `apps/` follows this mandatory structure:

- `models.py` — models and database logic
- `services.py` — ALL business logic goes here
- `views.py` — orchestration only: call a service, return a `Response`
- `serializers.py` — validation and serialization
- `urls.py` — app routes
- `admin.py` — model registration for the Django admin
- `tests/` — folder with `test_models.py`, `test_services.py`, `test_views.py`

### Services vs views rule

- Views do NOT contain business logic
- Views do NOT call the Anthropic API directly
- Views do NOT make complex ORM queries
- All of the above lives in `services.py`

### HTTP response format

Every successful response uses the envelope:

```json
{"data": ..., "message": "..."}
```

Errors use:

```json
{"error": "...", "detail": "..."}
```

with the appropriate HTTP status code. Use `get_object_or_404` instead of
letting a `DoesNotExist` turn into a 500.

### Default authentication

All endpoints require JWT unless explicitly stated otherwise. Public endpoints
(no auth): `POST /api/auth/register/`, `POST /api/auth/login/`,
`POST /api/auth/google/`, `POST /api/auth/refresh/`, `POST /api/auth/password-reset/`,
`POST /api/auth/password-reset-confirm/`, `POST /api/auth/confirm-email/`, and
the two payment webhooks (`POST /api/payments/webhook/{stripe,mercadopago}/`,
which authenticate by HMAC signature instead of JWT).

### Migrations

- Never edit a migration that has already been applied
- Always run `makemigrations --dry-run` before `makemigrations`
- Name migrations descriptively if Django generates a generic name
- Migrations are committed — never in `.gitignore`

### Tests

- Each app has its own `tests/` folder
- One file per layer: `test_models.py`, `test_services.py`, `test_views.py`
- Service tests mock the Anthropic API and the payment providers — never hit the real APIs
- Always test: happy path, unauthenticated (401), invalid data (400)
- Run `python manage.py test apps/` before any important commit (503 tests today)

### Linting and formatting

- Tool: **Ruff** (replaces black + isort + flake8)
- Config in `pyproject.toml` (`[tool.ruff]`)
- `make lint` — check
- `make format` — apply formatting
- `make lint-fix` — auto-fix what it can
- Migrations are excluded from linting
- Tests have `flake8-bugbear` (`B`) disabled by their nature

### Naming

- Models: PascalCase singular (`ScanEntry`, `MealEntry`, `Recipe`)
- Serializers: `ModelNameSerializer`, `ModelNameCreateSerializer` if input differs
- Views: `ModelNameListView`, `ModelNameDetailView`, `ModelNameViewSet`
- URLs: kebab-case (`/api/scanner/history/`, `/api/diary/entries/`)
- Files: snake_case
- Constants: UPPER_SNAKE_CASE, at the top of the file or in `apps/appname/constants.py`

### Adding a new app

1. `python manage.py startapp <name>` inside `apps/`
2. Move it under `apps/<name>/` manually if needed
3. Create the `tests/` folder with `__init__.py`
4. Register it in `config/settings/base.py` as `"apps.<name>"`
5. Create `apps/<name>/urls.py` and include it from `config/urls.py`
6. Never create apps at the project root

### Hard rules

- Never hardcode API keys — always read from the environment via `django-environ`
- Never let 500s happen where 404s belong — use `get_object_or_404`
- All Markdown docs (README, CLAUDE.md, AGENTS.md, docs/) are written in English

## Authentication

- JWT via SimpleJWT
- Google login verifies ID tokens server-side against `GOOGLE_CLIENT_ID`
- Access token: 60 min
- Refresh token: 7 days, rotates on use, blacklisted after rotation
- Header format: `Authorization: Bearer <access_token>`
- Login is protected by django-axes (lockout after 5 failures in 10 min per IP)

## User model

Custom model at `apps/users/models.py`. Uses email as USERNAME_FIELD (no username).
Key fields: `is_celiaca`, `is_diabetica`, `is_lactosa`, `fit_goal`,
`weight_kg`, `height_cm`, `age`, `activity_level`, `tdee_kcal`,
`daily_calorie_target`, `onboarding_complete`, `is_pro`, `is_email_verified`,
`prefer_local_ingredients`. Personal scanner overrides live in the related
`UserTrigger` model.

## TDEE calculation

Lives in `apps/users/utils.py`.
Uses the Mifflin-St Jeor equation.
Always call `calculate_tdee()` and `calculate_calorie_target()` from utils —
never inline the formula anywhere else.

## Scanner

- The Anthropic call and all parsing live in `apps/scanner/services.py`
  (`analyze_scan_image`). The system prompt is condition-aware and folds in the
  user's confirmed `UserTrigger` ingredients.
- `ScanEntry` stores: `verdict`, `risk_level`, `brand`, `macros` (JSON parsed
  from the nutrition table, never fabricated), `unreadable_reason` (set only
  when an `unknown` verdict is caused by an unreadable image), cross-
  contamination flag, `hidden_ingredients`, `suggested_complements`,
  `idempotency_key`.
- An `unknown` verdict always replaces the model text with actionable copy
  (see `_UNREADABLE_MESSAGES` / `_UNREADABLE_DEFAULT`) — this is intentional and
  test-enforced; do not "fix" it to keep the raw model text.
- The API-error fallback returns a graceful `unknown` entry without consuming
  quota.

## Monthly scan quota

The free tier is capped at `FREE_MONTHLY_SCAN_LIMIT` (30) scans per calendar
month (UTC); Pro is unlimited. All logic lives in `apps/payments/services.py`:

- **Counter on `Subscription`.** `scans_used` (PositiveInteger) + `scans_period_start`
  (first of the current month). A lazy reset (`reset_scan_period_if_needed`)
  zeroes the counter when a new month starts — no cron needed.
- **Atomic reserve-before-use.** The scanner flow calls `reserve_scan_quota(user)`
  BEFORE the model call: it locks the subscription row (`select_for_update`),
  applies the reset, and either consumes one scan or raises `ScanQuotaExceeded`.
  This closes the check-then-increment race, so concurrent requests can't
  oversubscribe the cap.
- **Refund on failure.** If the model call fails, `refund_scan_quota(user)`
  returns the reserved scan (floored at zero). Idempotency replays return before
  reserving, so they never consume quota.
- **The view keeps a fast pre-check** (`check_scan_quota`) for an immediate 429,
  and also catches `ScanQuotaExceeded` raised from the service (concurrent race).

## Payments

- Stripe (USD) and MercadoPago (LATAM/ARS) hosted checkout; all provider calls
  live in `apps/payments/services.py` (SDK clients are thin-wrapped for mocking).
- Webhooks are HMAC-verified and idempotent by `external_subscription_id`
  (a redelivery never grants a second period).
- `activate_pro` mirrors the plan onto `User.is_pro` (a user-facing cache); the
  scanner quota keys off `Subscription.is_pro`.
- `python manage.py expire_subscriptions` (VPS cron) downgrades expired Pro
  plans back to free.

## CI runner: ephemeral `[self-hosted, build, lumina-w]`

CI and automation jobs run on ephemeral JIT runners of the `lumina-w` org on the build VPS
(VPS A). One listener (`gha-listener-lumina-w.service`, system user `gha-runner`, rootless
Docker) registers a single-use runner per job inside a `--rm` container with no volumes, no
host Docker socket, `cap-drop ALL` and `no-new-privileges`. One job at a time: jobs from every
repo in the org share one queue. The shared workflows in `lumina-w/agents` get the runner
through their `runner-label: '["self-hosted", "build", "lumina-w"]'` input.

| Moved to `[self-hosted, build, lumina-w]` | Still on `ubuntu-latest` | Why |
|---|---|---|
| `ci.yml` → `lint`, `migrations`, `test`; `cd-*.yml` → `test`; `pr-title.yml`, `validate-pr-base.yml`; `commit-lint.yml`; `promote-dev-to-stg.yml`; `automerge-dev.yml`, `delete-merged-branches.yml`, `claude.yml`, `claude-code-review.yml` | `cd-*.yml` → `docker-publish` | Image build: pending the kaniko design (builds without a Docker daemon) |

A job can only move to the ephemeral runner if it needs no Docker daemon (`services:`,
`container:`, actions that `docker run`, image builds) and no `sudo`/`apt-get`.

## Git

<!-- shared-git-flow:start -->

### Shared git flow

This section is identical in the eight Lúmina W repos: `terracore-back`, `terracore-front`, `terracore-page`, `okroot-back`, `okroot-front`, `okroot-page`, `luminaw-page` and `blog-w`. Change it in all eight in the same task, or not at all.

**Branches.** Flow `dev -> stg -> main`. Every task starts from an up-to-date `dev`, never from `stg` or `main`, on a branch named `<type>/<short-kebab-case-description>`. Types: `feature`, `fix`, `chore`, `refactor`, `docs`, `test`, `security`. Dependabot's `dependabot/` branches are exempt. Branch names are a convention: no CI check enforces them.

**Commits and PR titles.** Conventional Commits: `<type>(<scope>): <imperative summary>`, in English, lowercase after the colon, no trailing period, at most 72 characters, no em-dash (U+2014). The scope is mandatory.

- Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`.
- Scopes: `api`, `ui`, `db`, `auth`, `ci`, `deploy`, `docs`, `config`, `tests`, `security`, `deps`, `core`, `seo`, `a11y`.

`.commitlintrc.json` enforces both lists, the mandatory scope and the length. `commit-lint.yml` checks every pushed commit and `pr-title.yml` checks the PR title, which is what lands on the base branch after the squash merge. No tool checks the em-dash rule: apply it by hand. Where a repo has a `.github/dependabot.yml`, its commit prefixes are `chore(deps)` for packages and images and `chore(ci)` for GitHub Actions, so its PRs pass the same checks.

**Pull requests.** Base `dev`, not a draft, one branch and one PR per task. The body is in English with `## What`, `## Why`, `## Test plan` and `## Not verified`; only tick a test-plan item that was actually run, naming the command and its result. Promotion is PR-only and one stage at a time, `dev -> stg` then `stg -> main`, and `validate-pr-base.yml` rejects any other base and head pair. The one exception is a head whose tree is identical to `dev` or `stg` (`git diff --quiet`), the only way to resolve a promotion conflict while both branches are protected. That check reads the base from the event payload, so after retargeting a PR, edit its title or body to fire a fresh `edited` event instead of re-running the old job.

**Claude.** Claude may commit, push and open the PR without asking: this flow is the standing authorization, for the autonomous dev agent (`claude.yml`) and interactive runs alike. Four layers apply, each one only narrowing the one above it:

1. `~/.claude/CLAUDE.md` on the user's machine: cross-repo defaults.
2. Global hooks on the user's machine: what runs or is blocked before a tool call.
3. This repo's `CLAUDE.md`, which wins over layer 1 where they overlap.
4. The `claude_args` of `claude.yml` (its `--allowedTools` list, where it has one), the hard ceiling for the autonomous run its label triggers.

Claude never pushes directly to `dev`, `stg` or `main`, never merges a PR into `dev` by hand and never merges into `stg` or `main`.

**Merging into `dev` is automatic.** `automerge-dev.yml` arms squash auto-merge on every non-draft PR into `dev` from a branch of this repo, with no label and no human step. Branch protection holds the merge until the required checks are green and the branch is up to date; a red check leaves the PR open. Two kinds of PR are left out on purpose. Fork PRs, so an outside branch cannot merge itself. Dependabot PRs (author `dependabot[bot]`), which wait for the user to review and merge them. The job reads the PR author, not `github.actor`, which changes when someone reopens the PR, and it does not exclude every bot, since a PR opened by the `claude.yml` agent can have a bot author. Everything else merges with 0 approvals once CI is green, including a PR nobody read: that is the accepted trade-off.

Auto-merge is armed with the `PROMOTE_TOKEN` secret, not with the workflow's `GITHUB_TOKEN`. A merge armed with `GITHUB_TOKEN` is made by `github-actions[bot]`, and GitHub starts no workflow for what that token does: no `push` workflow ran on `dev` and the head branch was not deleted. With `PROMOTE_TOKEN` the merge is made by the token's owner, like a manual merge. If the secret is missing, the job fails with an explicit error and the PR stays open.

**Promotions.** `dev -> stg`: `promote-dev-to-stg.yml` opens the PR daily at 10:00 UTC (05:00 Colombia) and merges it once the required checks pass. It opens and merges with the same `PROMOTE_TOKEN`, but waits on the checks with the workflow's own `GITHUB_TOKEN` (`checks: read`, `statuses: read`, `actions: read`): a fine-grained token cannot be granted read access to checks, so `gh pr checks` fails with it and the PR stays open. GitHub may start the scheduled run hours late. Outside that scheduled job, only the user merges it. `stg -> main`: always merged by the user, by hand, with no exception; green checks are a precondition, never a trigger.

**Branch cleanup.** "Automatically delete head branches" is on. On top of it, `delete-merged-branches.yml` runs every 12 hours (04:30 and 16:30 UTC) and deletes the branches of PRs merged into `dev`, skipping `dev`, `stg`, `main`, the default branch, protected and fork branches, branches with an open PR and any branch whose tip moved past the merged PR's head. Run it by hand from Actions with `dry_run` to list what it would delete.

**Shared files.** `automerge-dev.yml`, `commit-lint.yml`, `pr-title.yml`, `validate-pr-base.yml`, `delete-merged-branches.yml`, `promote-dev-to-stg.yml` and `.commitlintrc.json` are byte-identical in the eight repos. What differs per repo is `ci.yml`, which runs that stack's gates on every PR (see this repo's done criteria), and the list of required checks in branch protection.

<!-- shared-git-flow:end -->

**CI in this repo.** `.github/workflows/ci.yml` runs on pull requests only (opened, synchronize, reopened), not on push. Three jobs: `Lint (ruff)` (`ruff check` + `ruff format --check`), then `Check migrations` (`makemigrations --check --dry-run`) and `Tests` (`manage.py test apps/`), which both wait for lint. All three must be green before merging.

### Issue labels

- `dev-ft-ready`: triggers the dev agent (GitHub Actions)
- `testing-qa-ready`: triggers QA E2E (OpenClaw)
- `testing-sec-ready`: triggers security SAST/DAST
- `priority:critical` / `priority:high` / `priority:medium` / `priority:low`
- `feature`, `bug`

## Commands allowed without confirmation

Read-only and local verification: `git status|log|diff|branch -a`, `make lint`,
`make format`, `make test`, `ruff check .`, `ruff format . --check`,
`python manage.py check`, `python manage.py makemigrations --dry-run`.

## Task done criteria

- `make lint` (`ruff check .`) and `ruff format . --check` clean
- `make test` (`python manage.py test apps/`, 494 tests as of this writing) passing
- If models changed: a generated, descriptively-named migration committed alongside,
  and `python manage.py makemigrations --check --dry-run` clean (CI runs it)
- CLAUDE.md/README updated if the change touches deps, migrations, models, endpoints,
  routes, env vars, commands, or CI

## Do not

- Do NOT use `django-rest-auth` or `dj-rest-auth`
- Do NOT put frontend code, HTML, or templates anywhere
- Do NOT use `pipenv` or `poetry` — use pip + the `requirements/` folder
- Do NOT create migrations manually — always use `makemigrations`
- Do NOT modify `AUTH_USER_MODEL` after the initial migration
- Do NOT add fields to the User model without checking this file first
- Do NOT commit `.env` — `.env.example` only
- Do NOT put Anthropic API calls in views — always in `services.py`

## Phase status

- Phase 0 ✅ — Project setup, custom User model, JWT auth, TDEE calculation,
  django-axes brute-force protection, DRF throttling, OpenAPI schema.
- Phase 1 ✅ — Scanner (Anthropic + risk levels + trigger overrides),
  Diary (DayLog + MealEntry + DailyHealthLog + week summary),
  Recipes (curated library + auto-filter by condition + favorites +
  shopping list), Insights (weekly summary + streak + glycemic +
  water tracker), Sync (offline-first batch + idempotency), Market
  (weekly market from a base-food catalog).
- Phase 2 ⏳ — "What's in my fridge" matcher (planned, not yet
  implemented; the placeholder tests were removed in `08b010d`).
- Phase 3 ✅ — Monetization: Payments backend (apps/payments — Subscription
  model, MercadoPago + Stripe checkout, signed webhooks, free/Pro plan limits,
  monthly scan quota, auto-downgrade via `expire_subscriptions`). Scanner v2
  (brand + macros parsing + unreadable reasons). Frontend deploy integration ✅.

## Deployment target

- Platform: Hostinger VPS with Docker Compose. CI builds and scans the separate
  `okroot-front` and `okroot-back` images, pushes immutable digests to GHCR, and
  the VPS only pulls them. No application image is built on the VPS.
- Environment variables live in the untracked VPS `.env` file, never in code.
- Deploy: pull both application images, back up PostgreSQL, run `migrate
  --noinput` and `createcachetable`, then recreate the Compose services.
- Health check: `/api/schema/`.
- Production trusts `X-Forwarded-Proto` (`SECURE_PROXY_SSL_HEADER`) behind
  Nginx, and uses `DatabaseCache` (the `django_cache` table) so DRF
  throttle counters are shared across Gunicorn workers.
- Static files: WhiteNoise (`CompressedManifestStaticFilesStorage`).
- Runbook: `docs/DEPLOYMENT.md`. Staging and production use isolated Compose
  projects behind host Nginx. `ops/validate-production.sh` must pass before any
  deploy; `ops/deploy-front.sh` restores the previous frontend digest if the
  internal health check fails.

## Offline-first sync

The PWA frontend buffers create operations while offline (scans, diary
entries, recipe favorites) and drains them through `POST /api/sync/batch/`
when the device reconnects. Decisions worth knowing before touching this
code:

- **Idempotency lives in `services.py`, not views.** Every offline-capable
  create endpoint accepts an optional `idempotency_key` (UUID v4) and
  forwards it to its service. The service checks
  `(user, idempotency_key)` first and returns the existing row on a hit —
  same return shape, no duplicate insert. Don't replicate this logic in
  views or serializers.
- **Two fields on each affected model.** `ScanEntry`, `MealEntry`, and
  `RecipeFavorite` carry `idempotency_key` (UUID, unique, nullable) and
  `synced_at` (DateTime, nullable). Online posts leave both NULL; sync'd
  rows are stamped on creation. `idempotency_key` is immutable once set.
- **`PendingOperation` is an audit log, not state.** The batch endpoint
  writes one row per `idempotency_key` with `status = synced | failed`.
  The actual entity lives in its own app. No payload contents are stored
  in `PendingOperation` (the client keeps them until acked).
- **No server-side retry.** A per-op failure goes into the response's
  `failed[]` list and that's the end of the server's responsibility. The
  client retries on its next sync.
- **JWT lifetimes are unchanged.** 60 min access / 7 day refresh,
  rotating. Sync does not relax these — a 401 from `/api/sync/batch/`
  means the user must re-authenticate.
- **Logging.** Use the `apps.sync.services` logger
  (`sync.batch.{start,op_failed,done}`) — don't add per-app sync logs.

See `docs/API.md` for the public endpoint contract.
