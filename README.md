# root-back

Django REST API for **Root** — a nutrition PWA for people with celiac
disease, diabetes, and/or lactose intolerance.

Frontend: `wavival/root-web` (React + Vite).

---

## Status

| Phase | Status |
|-------|--------|
| 0 — Project setup, custom User, JWT, TDEE | ✅ |
| 1 — Scanner (Anthropic), Diary (MealEntry + DailyHealthLog), Recipes base | ✅ |
| 2 — Recipe ingredients, favorites, shopping list, "what's in my fridge" | ✅ |
| 3 — Insights (weekly, streak, glycemic, water) | ✅ |
| 4 — Monetization (MercadoPago, Stripe) | ⏳ |

Test suite: 176 tests passing.

---

## Tech stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.12 |
| Framework | Django 5.1 + Django REST Framework 3.15 |
| Auth | SimpleJWT (JWT, rotating refresh tokens) |
| Database | PostgreSQL (SQLite in development) |
| API docs | drf-spectacular (OpenAPI 3) |
| AI | Anthropic API (Claude vision) |
| Storage | Cloudinary (optional; local MEDIA_ROOT fallback) |
| Deployment | Railway |

---

## Local setup

```bash
git clone https://github.com/wavival/root-back.git
cd root-back

python3.12 -m venv .venv
source .venv/bin/activate

pip install -r requirements/development.txt

cp .env.example .env
# Edit .env — at minimum set SECRET_KEY and ANTHROPIC_API_KEY.

python manage.py migrate
python manage.py createsuperuser   # optional
python manage.py runserver
```

Server starts at `http://localhost:8000`.

- Admin: `http://localhost:8000/admin/`
- Swagger UI: `http://localhost:8000/api/docs/`
- ReDoc: `http://localhost:8000/api/redoc/`
- OpenAPI schema: `http://localhost:8000/api/schema/`

---

## API overview

All endpoints under `/api/`. Response envelope:
- Success: `{"data": …, "message": "…"}`
- Error: `{"error": "…", "detail": "…"}`

Auth via JWT: `Authorization: Bearer <access_token>`.

### Auth (`/api/auth/`)
`register/`, `login/`, `refresh/`, `logout/`, `me/`, `profile/`, `onboarding/`,
`triggers/`, `triggers/<id>/`.

### Scanner (`/api/scanner/`)
`scan/` (POST multipart image — Claude vision), `history/`, `<id>/`.

### Diary (`/api/diary/`)
`entries/` (CRUD), `summary/`, `summary/week/`,
`health/` (upsert per day), `health/week/`.

### Recipes (`/api/recipes/`)
`/`, `shopping-list/`, `from-fridge/` (POST `{"ingredients": [...]}`).

### Insights (`/api/insights/`)
`weekly/`, `streak/`, `glycemic/` (diabetic only),
`water/` (GET/PATCH glasses 0–8).

### Docs (`/api/`)
`schema/`, `docs/`, `redoc/`.

Full spec with request/response shapes: see Swagger UI or
[`API_CONSUMPTION.md`](./API_CONSUMPTION.md).

---

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | Yes (prod) | Django secret key (50+ random chars) |
| `DJANGO_SETTINGS_MODULE` | No | Defaults to `config.settings.development` |
| `DATABASE_URL` | Prod | PostgreSQL URL. Falls back to SQLite in dev |
| `ALLOWED_HOSTS` | Prod | Comma-separated |
| `CORS_ALLOWED_ORIGINS` | No | Comma-separated, no spaces |
| `ANTHROPIC_API_KEY` | Required for scanner | Used by `apps/scanner/services.py` |
| `CLOUDINARY_URL` | Optional | If set, uploaded images go to Cloudinary |

See [`.env.example`](./.env.example) for the complete annotated list.

---

## Running tests

```bash
python manage.py test apps/
```

With coverage:
```bash
coverage run --source=apps manage.py test apps/
coverage report -m
```

---

## Formatting

```bash
black . --line-length=88
isort . --profile black
```

Both pinned in `requirements/development.txt`.

---

## More docs

- [`CLAUDE.md`](./CLAUDE.md) — architecture conventions, do-not list,
  full endpoint inventory.
- [`DEPLOY.md`](./DEPLOY.md) — Railway deployment guide.
- [`API_CONSUMPTION.md`](./API_CONSUMPTION.md) — frontend integration
  guide (auth flow, common patterns, examples).
