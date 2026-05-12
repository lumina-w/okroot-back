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
- drf-spectacular for OpenAPI schema (Swagger UI + ReDoc)
- Anthropic API for AI-powered label scanning
- Cloudinary for image storage (optional; local MEDIA_ROOT fallback)
- Railway for production deployment

## Project structure

All apps live inside `apps/`. Never create apps at the root level.

```
apps/
├── users/      # Auth + user profile + TDEE + UserTrigger
├── scanner/    # Food label scanning via Anthropic vision
├── diary/      # Food log (MealEntry) + symptom log (DailyHealthLog)
├── recipes/    # Recipe library + ingredients + favorites + shopping list
└── insights/   # Weekly correlations, streak, glycemic, water tracker
```

## Phase status

- Phase 0 ✅ — Project setup, custom User model, JWT auth, TDEE calculation
- Phase 1 ✅ — Scanner (Anthropic vision + trigger-aware risk model),
  Diary (MealEntry + DailyHealthLog), Recipes base
- Phase 2 ✅ — Recipe ingredients, favorites, shopping list aggregation,
  `?local_only=` filter, "what's in my fridge" matcher
- Phase 3 ✅ — Insights (weekly correlations, streak, glycemic, water)
- Phase 4 ⏳ — Monetization, MercadoPago, Stripe

## Models per app

- `apps/users`: `User` (custom, email as USERNAME_FIELD), `UserTrigger`.
- `apps/scanner`: `ScanEntry`.
- `apps/diary`: `MealEntry`, `DailyHealthLog`.
- `apps/recipes`: `Recipe`, `RecipeIngredient`, `RecipeFavorite`.
- `apps/insights`: `WaterLog`.

### User model

Custom model at `apps/users/models.py`. Uses email as USERNAME_FIELD.
Key fields: `is_celiaca`, `is_diabetica`, `is_lactosa`, `fit_goal`,
`weight_kg`, `height_cm`, `age`, `activity_level`, `tdee_kcal`,
`daily_calorie_target`, `prefer_local_ingredients`, `is_pro`,
`onboarding_complete`.

### Critical services / utils

- `apps/users/utils.py`: `calculate_tdee`, `calculate_calorie_target`
  (Mifflin-St Jeor). Never inline the formula anywhere else.
- `apps/scanner/services.py`: `scan_label(image, user)`,
  `build_system_prompt(user)` (injects confirmed UserTriggers),
  `_apply_trigger_overrides` (deterministic substring safety net over
  the LLM verdict).
- `apps/diary/services.py`: `get_daily_summary`, `get_weekly_summary`.
- `apps/recipes/services.py`: `get_shopping_list`,
  `find_recipes_from_fridge`.
- `apps/insights/services.py`: `get_weekly_summary` (macros + alerts +
  skin correlation), `get_streak`, `get_glycemic_data` (diabetic only,
  estimated GL with default GI=60 — informational, not medical).

## Endpoints

All endpoints require JWT auth (`Authorization: Bearer <access>`) unless
marked PUBLIC. Response envelope: `{"data": …, "message": …}` for success,
`{"error": …, "detail": …}` for errors.

### Auth (`/api/auth/`)
- `POST /register/` PUBLIC
- `POST /login/` PUBLIC
- `POST /refresh/` PUBLIC
- `POST /logout/`
- `GET /me/`
- `PATCH /profile/`
- `POST /onboarding/`
- `GET|POST /triggers/`
- `DELETE /triggers/<id>/`

### Scanner (`/api/scanner/`)
- `POST /scan/` — multipart `image` (jpeg/png/webp, ≤5 MiB).
- `GET /history/`
- `GET|DELETE /<id>/`

### Diary (`/api/diary/`)
- `GET|POST /entries/` — filters: `?date=YYYY-MM-DD`, `?meal_type=`.
- `GET|PATCH|DELETE /entries/<id>/`
- `GET /summary/?date=YYYY-MM-DD`
- `GET /summary/week/?end_date=YYYY-MM-DD`
- `GET|POST /health/?date=YYYY-MM-DD` — POST upserts by `user+date`.
- `GET /health/week/?end_date=YYYY-MM-DD` — `glucose_avg` only when
  `user.is_diabetica`.

### Recipes (`/api/recipes/`)
- `GET /?local_only=true|false` — silently applies
  `user.prefer_local_ingredients` if no explicit param.
- `GET /shopping-list/` — aggregated from favorited recipes.
- `POST /from-fridge/` — body `{"ingredients": [...]}`; returns recipes
  whose every ingredient is a case-insensitive substring of some fridge
  item; supports `?local_only=` like the list endpoint.

### Insights (`/api/insights/`)
- `GET /weekly/` — 7-day macros + protein/fiber alerts +
  skin-correlation alert (diabetic only, ≥2 flare days).
- `GET /streak/` — consecutive days with at least one MealEntry.
- `GET /glycemic/` — diabetic only (403 otherwise); estimated GL.
- `GET|PATCH /water/` — auto-creates today's log; `glasses` ∈ [0, 8].

### API documentation (`/api/`)
- `GET /api/schema/` — OpenAPI 3 schema (JSON/YAML).
- `GET /api/docs/` — Swagger UI (interactive).
- `GET /api/redoc/` — ReDoc UI (alternative).

## Settings structure

- `config/settings/base.py` — shared settings, REST_FRAMEWORK config,
  throttling (anon=20/h, user=200/h), drf-spectacular config.
- `config/settings/development.py` — DEBUG=True, SQLite fallback,
  debug-toolbar opt-in.
- `config/settings/production.py` — strict, no fallbacks, SSL redirect,
  HSTS, secure cookies, content-type/XSS/X-Frame headers, WhiteNoise.
- Default: `DJANGO_SETTINGS_MODULE=config.settings.development`.

## Authentication

- JWT via SimpleJWT.
- Access token: 60 min. Refresh token: 7 days, rotates on use,
  blacklisted after rotation.
- Header format: `Authorization: Bearer <access_token>`.
- Public endpoints (no auth required):
  - `POST /api/auth/register/`
  - `POST /api/auth/login/`
  - `POST /api/auth/refresh/`
  - `GET /api/schema/`, `/api/docs/`, `/api/redoc/`

## Throttling

Global defaults via `REST_FRAMEWORK.DEFAULT_THROTTLE_RATES`:
- Anonymous: 20/hour
- Authenticated user: 200/hour

Backed by Django cache. In production use Redis/Memcached as `CACHES`
backend — `LocMemCache` is per-process and won't survive restarts.

## Code conventions

- Views: use `APIView` for simple endpoints; `ModelViewSet` only when
  full CRUD is needed.
- Never put business logic in views — use service functions or model
  methods.
- Serializers validate. Views orchestrate. Models store.
- All endpoints return consistent JSON:
  - Success: `{"data": ..., "message": "..."}`
  - Error: `{"error": "...", "detail": "..."}`
- Use `get_object_or_404` — never let 500s happen where 404s belong.
- All endpoints require authentication unless explicitly noted public.
- Never hardcode API keys — always read from environment via
  `django-environ`.
- For drf-spectacular: set `serializer_class` on `APIView` subclasses
  whenever a natural model serializer fits, so the schema generator
  picks it up. Views returning custom dicts may use
  `@extend_schema(responses=…)` or accept the generic shape.

## Naming conventions

- Models: PascalCase singular (`ScanEntry`, `MealEntry`, `Recipe`).
- Serializers: `ModelNameSerializer`, `ModelNameCreateSerializer` if
  input differs.
- Views: `ModelNameListView`, `ModelNameDetailView`, or
  `ModelNameViewSet`.
- URLs: kebab-case (`/api/scanner/history/`, `/api/diary/entries/`).
- Files: snake_case.
- Constants: UPPER_SNAKE_CASE, at top of file or in
  `apps/appname/constants.py`.

## Testing

- Tests live in `apps/<appname>/tests/` as a package.
- Files: `test_models.py`, `test_services.py`, `test_views.py`, plus
  feature-specific files like `test_dailyhealthlog.py`,
  `test_usertrigger.py`, `test_shopping_list.py`,
  `test_local_ingredients.py`, `test_from_fridge.py`,
  `test_scanner_layered.py`, `test_insights.py`.
- Use `APIClient` from DRF for endpoint tests.
- Always test: happy path, unauthenticated request (expect 401),
  invalid data (expect 400).
- Mock external services (Anthropic, Cloudinary). Do not consume real
  API quota in tests.
- Run all tests: `python manage.py test apps/`.
- Current suite: 176 tests.

## Formatting and linting

- `black . --line-length=88`
- `isort . --profile black`
- Both pinned in `requirements/development.txt`.

## Do not

- Do NOT use `django-rest-auth` or `dj-rest-auth`.
- Do NOT put frontend code, HTML, or templates anywhere.
- Do NOT use `pipenv` or `poetry` — use pip + requirements/ folder.
- Do NOT create migrations manually — always use `makemigrations`.
- Do NOT modify `AUTH_USER_MODEL` after initial migration.
- Do NOT add fields to the `User` model without checking this file
  first.
- Do NOT commit `.env` — `.env.example` only.
- Do NOT put Anthropic API calls in views — always in `services.py`.
- Do NOT bypass the trigger-aware safety net in `scanner.services` —
  it forces `risk_level='contains'` deterministically when an LLM
  verdict could miss a confirmed user trigger.
- Do NOT inline the TDEE formula. Always call
  `apps.users.utils.calculate_tdee` / `calculate_calorie_target`.

## Deployment target

- Platform: Railway.
- Environment variables set in Railway dashboard — never in code.
- `Procfile`: `web: gunicorn config.wsgi:application --workers 2 --bind 0.0.0.0:$PORT`.
- Static files: WhiteNoise.
- Media: Cloudinary when `CLOUDINARY_URL` is set; local `MEDIA_ROOT`
  otherwise.
