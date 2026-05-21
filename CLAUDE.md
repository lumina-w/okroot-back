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
├── users/      # Auth + user profile + TDEE calculation        — implemented
├── scanner/    # Food label scanning via Anthropic API         — implemented
├── diary/      # Daily food log + macros + health log          — implemented
├── recipes/    # Curated recipe library + favorites + shopping — implemented
├── insights/   # Weekly summary, streak, glycemic, water       — implemented
└── sync/       # Offline-first batch sync + idempotency log    — implemented
```

## Settings structure

- `config/settings/base.py` — shared settings
- `config/settings/development.py` — dev overrides (DEBUG=True, SQLite fallback)
- `config/settings/production.py` — prod overrides (strict, no fallbacks)
- Default: `DJANGO_SETTINGS_MODULE=config.settings.development`

## Convenciones del proyecto

### Estructura de una app Django

Cada app en `apps/` sigue esta estructura obligatoria:

- `models.py` — modelos y lógica de base de datos
- `services.py` — TODA la lógica de negocio va aquí
- `views.py` — solo orquesta: llama services, devuelve `Response`
- `serializers.py` — validación y serialización
- `urls.py` — rutas de la app
- `admin.py` — registro de modelos para el admin de Django
- `tests/` — carpeta con archivos `test_models.py`, `test_services.py`, `test_views.py`

### Regla services vs views

- Las views NO contienen lógica de negocio
- Las views NO llaman directamente a la Anthropic API
- Las views NO hacen queries ORM complejas
- Todo eso va en `services.py`

### Formato de respuesta HTTP

Todas las respuestas exitosas usan el envelope:

```json
{"data": ..., "message": "..."}
```

Los errores usan:

```json
{"error": "...", "detail": "..."}
```

con el HTTP status code apropiado. Usá `get_object_or_404` en lugar
de dejar que un `DoesNotExist` se convierta en 500.

### Autenticación por defecto

Todos los endpoints requieren JWT salvo que se diga explícitamente
lo contrario. Public endpoints (no auth):
`POST /api/auth/register/`, `POST /api/auth/login/`, `POST /api/auth/refresh/`,
`POST /api/auth/password-reset/`, `POST /api/auth/password-reset-confirm/`.

### Migraciones

- Nunca edites una migración ya aplicada
- Siempre corré `makemigrations --dry-run` antes de `makemigrations`
- Nombrá las migraciones descriptivamente si Django genera un nombre genérico
- Las migraciones van commiteadas — nunca en `.gitignore`

### Tests

- Cada app tiene su carpeta `tests/`
- Un archivo por capa: `test_models.py`, `test_services.py`, `test_views.py`
- Los tests de services mockean la Anthropic API — nunca llaman a la API real
- Always test: happy path, unauthenticated (401), invalid data (400)
- Corré `python manage.py test apps/` antes de cualquier commit importante

### Linting y formato

- Herramienta: **Ruff** (reemplaza black + isort + flake8)
- Configuración en `pyproject.toml` ([tool.ruff])
- `make lint` — chequea
- `make format` — aplica formato
- `make lint-fix` — corrige automáticamente lo que puede
- Las migraciones están excluidas del linting
- Los tests tienen `flake8-bugbear` (`B`) desactivado por su naturaleza

### Naming

- Models: PascalCase singular (`ScanEntry`, `MealEntry`, `Recipe`)
- Serializers: `ModelNameSerializer`, `ModelNameCreateSerializer` if input differs
- Views: `ModelNameListView`, `ModelNameDetailView`, `ModelNameViewSet`
- URLs: kebab-case (`/api/scanner/history/`, `/api/diary/entries/`)
- Archivos: snake_case
- Constantes: UPPER_SNAKE_CASE, al tope del archivo o en `apps/appname/constants.py`

### Agregar una nueva app

1. `python manage.py startapp nombre` dentro de `apps/`
2. Moverla manualmente a `apps/nombre/` si fuera necesario
3. Crear la carpeta `tests/` con `__init__.py`
4. Registrarla en `config/settings/base.py` como `"apps.nombre"`
5. Crear `apps/nombre/urls.py` e incluirla en `config/urls.py`
6. Nunca crear apps en la raíz del proyecto

### Reglas duras

- Never hardcode API keys — always read from environment via `django-environ`
- Never let 500s happen where 404s belong — use `get_object_or_404`

## Authentication

- JWT via SimpleJWT
- Access token: 60 min
- Refresh token: 7 days, rotates on use, blacklisted after rotation
- Header format: `Authorization: Bearer <access_token>`
- Public endpoints (no auth required):
  - `POST /api/auth/register/`
  - `POST /api/auth/login/`
  - `POST /api/auth/refresh/`
  - `POST /api/auth/password-reset/`
  - `POST /api/auth/password-reset-confirm/`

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

- Phase 0 ✅ — Project setup, custom User model, JWT auth, TDEE calculation,
  django-axes brute-force protection, DRF throttling, OpenAPI schema.
- Phase 1 ✅ — Scanner (Anthropic + risk levels + trigger overrides),
  Diary (DayLog + MealEntry + DailyHealthLog + week summary),
  Recipes (curated library + auto-filter by condition + favorites +
  shopping list), Insights (weekly summary + streak + glycemic +
  water tracker), Sync (offline-first batch + idempotency).
- Phase 2 ⏳ — "What's in my fridge" matcher (planned, not yet
  implemented; the placeholder tests were removed in `08b010d`).
- Phase 3 🚧 — Monetización: Payments backend ✅ (apps/payments —
  Subscription model, MercadoPago + Stripe checkout, signed webhooks,
  free/Pro plan limits, auto-downgrade via `expire_subscriptions`).
  Frontend deploy integration ⏳.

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
