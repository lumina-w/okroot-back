# AGENTS.md — Root Backend

Quick reference for AI agents (Codex, Claude Code, etc.) working in this
repo. For longer-form architectural notes, see `CLAUDE.md`. For the
public API contract, see `docs/API.md`.

## What this project is

Root is a nutrition PWA backend (Django 5 + DRF + PostgreSQL) for users
with celiac disease, diabetes, and/or lactose intolerance. This repo is
the API only; frontend lives in `wavival/root-web`.

## Stack

- Python 3.12, Django 5.1, Django REST Framework 3.15
- PostgreSQL in prod; SQLite fallback in dev
- SimpleJWT (60 min access / 7 day rotating refresh, blacklist-on-rotate)
- Anthropic SDK for label scanning (`anthropic.Anthropic`)
- Cloudinary for image storage
- WhiteNoise + Gunicorn on Railway
- django-axes (5 fails / 10 min IP lockout on `/api/auth/login/`)
- DRF throttling: 20/h anon, 200/h user
- Ruff for lint + format (no black / isort / flake8)

## Apps and their state

All apps live in `apps/` — never create one at the root.

| App        | What it does                                           | State |
| ---------- | ------------------------------------------------------ | ----- |
| `users`    | Custom user (email login), JWT auth, TDEE, onboarding, UserTrigger | implemented |
| `scanner`  | Anthropic-powered food-label analysis, 10/day free-tier rate limit | implemented |
| `diary`    | DayLog + MealEntry (4 meal types) + DailyHealthLog + week summary | implemented |
| `recipes`  | Recipe library auto-filtered by user conditions, favorites, shopping list, seed command | implemented |
| `insights` | Weekly nutrition summary, streak, glycemic data (diabetic-gated), water log | implemented |
| `sync`     | `POST /api/sync/batch/` offline-queue drain + `PendingOperation` audit log | implemented |

No "placeholder" apps remain. The "what's in my fridge" feature (Phase 2)
is not implemented; its placeholder tests were removed.

## Commands

```bash
# Setup
make install                 # pip install -r requirements/development.txt

# Run / migrate
make run                     # python manage.py runserver
make migrate                 # apply migrations
make makemigrations          # generate migrations from model changes
make shell                   # shell_plus from django-extensions
make superuser               # createsuperuser

# Tests
make test                    # python manage.py test apps/

# Lint / format (Ruff)
make lint                    # ruff check .
make format                  # ruff format .
make lint-fix                # ruff check . --fix && ruff format .

# Recipes seed
python manage.py seed_recipes
```

When debugging migrations: run `python manage.py makemigrations --dry-run`
before `makemigrations` and read the output. Don't blindly accept new
migrations — investigate drift.

## Architectural rules (do not violate)

- **Services own business logic.** Views are thin orchestrators that
  validate input via serializers, call a service, and wrap the result in
  the response envelope. Never put ORM queries beyond a single `.get` /
  `.filter` in a view.
- **Anthropic calls go in `services.py`.** Never in views, never in
  serializers, never in models.
- **Response envelope.** Success: `{"data": ..., "message": "..."}`.
  Error: `{"error": "...", "detail": "..."}` with HTTP status. Apply this
  uniformly — the `insights` envelope migration in `08b010d` was a
  consequence of this rule being violated.
- **JWT lifetimes are fixed.** 60 min access / 7 day rotating refresh.
  Sync does not relax these. Do not externalise these without good
  reason — they're hardcoded in `config/settings/base.py` on purpose.
- **Idempotency in services, not views.** Every offline-capable POST
  accepts `idempotency_key` (UUID v4) and forwards it to the service.
  The service checks `(user, idempotency_key)` first.
- **TDEE only in `apps/users/utils.py`.** Call `calculate_tdee()` /
  `calculate_calorie_target()` — never inline the Mifflin-St Jeor
  formula anywhere else.
- **All endpoints require auth** unless explicitly public. The three
  public endpoints are `register`, `login`, `refresh`.
- **Errors from the Anthropic API never bubble as 500.** The scanner
  service returns a `ScanEntry` with `verdict=unknown` and a fallback
  message instead.

## Files NOT to touch without an explicit instruction

- `apps/*/migrations/*.py` already committed — never edit. Generate a
  new migration if you need a schema change.
- `config/settings/production.py` — production hardening lives here. Do
  not lower SSL/HSTS settings or relax CORS without explicit ask.
- `CLAUDE.md` and `AGENTS.md` themselves — only update when the user
  asks for a doc pass or when architectural state genuinely changes.
- `.env` — never commit. `.env.example` is the canonical template.
- `db.sqlite3` — local dev artefact. Don't add it to git.
- `apps/users/models.py::User` — don't add fields without first reading
  `CLAUDE.md` and checking with the user.

## Prohibited patterns

- Lógica de negocio en views (queries complejas, llamadas a Anthropic,
  agregaciones manuales)
- Llamadas directas a `anthropic.Anthropic(...).messages.create(...)`
  fuera de `apps/scanner/services.py`
- System prompts hardcodeados en views — viven en
  `apps/scanner/services.build_system_prompt`
- Crear archivos `.py` en la raíz del proyecto fuera de `manage.py`
- Importar `from django.conf.settings.production import *` desde
  development o tests
- Tocar `AUTH_USER_MODEL` después de la migración inicial
- Usar `pipenv` / `poetry` — el proyecto usa `pip` + `requirements/`
- Agregar migraciones a `.gitignore`
- Bypass de hooks pre-commit / pre-push con `--no-verify`

## Conventions reminder

- **Models**: PascalCase singular (`ScanEntry`, `MealEntry`)
- **Serializers**: `ModelNameSerializer`, `ModelNameCreateSerializer` if input differs
- **Views**: `ModelNameListView`, `ModelNameDetailView`, `ModelNameViewSet`
- **URLs**: kebab-case (`/api/scanner/history/`)
- **Files**: snake_case
- **Constants**: UPPER_SNAKE_CASE at top of file or in `apps/appname/constants.py`

## When you're done

1. `make lint` and `make format` — both must exit 0
2. `make test` — 293 OK is the current baseline (2 ambient
   `cryptography` pyo3 failures are pre-existing on this host and
   should disappear in CI)
3. `python manage.py makemigrations --dry-run` — should report
   "No changes detected"
4. Commit with a descriptive message; never `--no-verify`
