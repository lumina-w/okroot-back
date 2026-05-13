# CLAUDE.md — Root Backend

## What this project is

Root is a nutrition PWA backend built with Django + DRF + PostgreSQL.
Target users: people with celiac disease, diabetes, and/or lactose intolerance.
This repo is the API only. Frontend lives in `wavival/root-web` (React + Vite).

## Owner

Valentina Ramírez — Founder & CEO, Lúmina W
GitHub: wavival

## Stack

- Python 3.12
- Django 5.1 + Django REST Framework 3.15
- PostgreSQL (SQLite fallback in dev)
- SimpleJWT for authentication
- Anthropic API for AI-powered label scanning
- Cloudinary for image storage
- Railway for production deployment

## Project structure

All apps live inside `apps/`. Never create apps at the root level.

```
apps/
├── users/      # Auth + user profile + TDEE calculation
├── scanner/    # Food label scanning via Anthropic API (Phase 1)
├── diary/      # Daily food log by meal type (Phase 1)
├── recipes/    # Curated recipe library (Phase 1)
├── insights/   # Weekly analytics (Phase 3 — placeholder)
└── sync/       # Offline-first batch sync + idempotency log
```

## Settings structure

- `config/settings/base.py` — shared settings
- `config/settings/development.py` — dev overrides (DEBUG=True, SQLite fallback)
- `config/settings/production.py` — prod overrides (strict, no fallbacks)
- Default: `DJANGO_SETTINGS_MODULE=config.settings.development`

## Code conventions

- Views: use `APIView` for simple endpoints, `ModelViewSet` only when full CRUD is needed
- Never put business logic in views — use service functions or model methods
- Serializers validate. Views orchestrate. Models store.
- All endpoints return consistent JSON:
  - Success: `{"data": ..., "message": "..."}`
  - Error: `{"error": "...", "detail": "..."}` with appropriate HTTP status
- Use `get_object_or_404` — never let 500s happen where 404s belong
- All endpoints require authentication unless explicitly noted as public
- Never hardcode API keys — always read from environment via `django-environ`

## Authentication

- JWT via SimpleJWT
- Access token: 60 min
- Refresh token: 7 days, rotates on use, blacklisted after rotation
- Header format: `Authorization: Bearer <access_token>`
- Public endpoints (no auth required):
  - `POST /api/auth/register/`
  - `POST /api/auth/login/`
  - `POST /api/auth/refresh/`

## User model

Custom model at `apps/users/models.py`. Uses email as USERNAME_FIELD.
Key fields: `is_celiaca`, `is_diabetica`, `is_lactosa`, `fit_goal`,
`weight_kg`, `height_cm`, `age`, `activity_level`, `tdee_kcal`,
`daily_calorie_target`, `onboarding_complete`, `is_pro`.

## TDEE calculation

Lives in `apps/users/utils.py`.
Uses Mifflin-St Jeor equation.
Always call `calculate_tdee()` and `calculate_calorie_target()` from utils —
never inline the formula anywhere else.

## Naming conventions

- Models: PascalCase singular (`ScanEntry`, `MealEntry`, `Recipe`)
- Serializers: `ModelNameSerializer`, `ModelNameCreateSerializer` if input differs
- Views: `ModelNameListView`, `ModelNameDetailView`, or `ModelNameViewSet`
- URLs: kebab-case (`/api/scanner/history/`, `/api/diary/entries/`)
- Files: snake_case
- Constants: UPPER_SNAKE_CASE, at top of file or in `apps/appname/constants.py`

## Testing

- Tests live in `apps/<appname>/tests/` as a package
- Files: `test_models.py`, `test_views.py`, `test_utils.py`
- Use `APIClient` from DRF for endpoint tests
- Always test: happy path, unauthenticated request (expect 401), invalid data (expect 400)
- Run all tests: `python manage.py test apps/`

## Do not

- Do NOT use `django-rest-auth` or `dj-rest-auth`
- Do NOT put frontend code, HTML, or templates anywhere
- Do NOT use `pipenv` or `poetry` — use pip + requirements/ folder
- Do NOT create migrations manually — always use `makemigrations`
- Do NOT modify `AUTH_USER_MODEL` after initial migration
- Do NOT add fields to the User model without checking this file first
- Do NOT commit `.env` — `.env.example` only
- Do NOT put Anthropic API calls in views — always in `services.py`

## Phase status

- Phase 0 🔄 — Project setup, custom User model, JWT auth, TDEE calculation
- Phase 1 ⏳ — Scanner, Diary, Recipes
- Phase 2 ⏳ — Recipe curation, "what's in my fridge" feature
- Phase 3 ⏳ — Insights dashboard, glycemic index, water tracker
- Phase 4 ⏳ — Monetization, MercadoPago, Stripe

## Deployment target

- Platform: Railway
- Environment variables set in Railway dashboard — never in code
- `Procfile`: `web: gunicorn config.wsgi:application --workers 2 --bind 0.0.0.0:$PORT`
- Static files: WhiteNoise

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
