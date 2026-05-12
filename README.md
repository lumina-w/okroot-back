# root-back

Django REST API for **Root** — a nutrition PWA that helps people with
celiac disease, diabetes, and/or lactose intolerance scan food labels,
log meals and symptoms, find safe recipes, and surface weekly
correlations between what they eat and how they feel.

Frontend: `wavival/root-web` (React + Vite). This repository is the
API only.

---

## Status

| Phase | Status |
|-------|--------|
| 0 — Project setup, custom User, JWT, TDEE | ✅ |
| 1 — Scanner (Anthropic), Diary (MealEntry + DailyHealthLog), Recipes base | ✅ |
| 2 — Recipe ingredients, favorites, shopping list, "what's in my fridge" | ✅ |
| 3 — Insights (weekly, streak, glycemic, water) | ✅ |
| 4 — Monetization (MercadoPago, Stripe) | ⏳ |

Test suite: 176 tests passing, 98 % coverage.

---

## Architecture

Standard Django + DRF service. JWT auth via SimpleJWT, PostgreSQL in
production (SQLite fallback in dev), Anthropic SDK called from inside
service functions (never from views), Cloudinary as optional media
storage with a local `MEDIA_ROOT` fallback. Response envelope is
uniform: `{"data": …, "message": …}` on success,
`{"error": …, "detail": …}` on error. Global throttling (anon 20/h,
user 200/h). OpenAPI 3 schema generated automatically by
drf-spectacular and served at `/api/docs/`.

No frontend code, templates, or HTML lives here.

---

## Project structure

```
root-back/
├── apps/
│   ├── users/      # Auth, custom User, UserTrigger, TDEE utils
│   ├── scanner/    # ScanEntry + Anthropic vision + trigger-aware risk
│   ├── diary/      # MealEntry + DailyHealthLog + summaries
│   ├── recipes/    # Recipe, ingredients, favorites, shopping list, fridge match
│   └── insights/   # Weekly correlations, streak, glycemic, water log
├── config/
│   ├── settings/
│   │   ├── base.py         # shared
│   │   ├── development.py  # DEBUG, SQLite fallback, debug-toolbar
│   │   └── production.py   # strict, HSTS, secure cookies, WhiteNoise
│   ├── urls.py             # /api/ router + /api/docs/
│   ├── wsgi.py
│   └── asgi.py
├── requirements/
│   ├── base.txt            # exact pins, all runtime deps
│   ├── development.txt     # +debug-toolbar, ipython, black, isort
│   └── production.txt      # +gunicorn, whitenoise
├── .env.example            # annotated env vars
├── manage.py
├── Procfile
└── README.md / CLAUDE.md
```

`CLAUDE.md` documents architectural conventions and the do-not list
for anyone (human or AI) modifying the codebase.

---

## Local setup

```bash
git clone https://github.com/wavival/root-back.git
cd root-back

python3.12 -m venv .venv
source .venv/bin/activate

pip install -r requirements/development.txt

cp .env.example .env
# At minimum set SECRET_KEY and ANTHROPIC_API_KEY.

python manage.py migrate
python manage.py createsuperuser   # optional
python manage.py runserver
```

Server starts at `http://localhost:8000`.

- Admin: `/admin/`
- Swagger UI: `/api/docs/`  ← interactive API reference
- ReDoc: `/api/redoc/`
- OpenAPI schema: `/api/schema/` (add `?format=json` for JSON)

For the full request/response shapes of every endpoint, use Swagger UI
or run codegen against `/api/schema/?format=json` — that is the source
of truth.

---

## API overview

All endpoints live under `/api/`. JWT auth via
`Authorization: Bearer <access>`.

| App | Prefix | What's there |
|-----|--------|--------------|
| Auth | `/api/auth/` | register, login, refresh, logout, me, profile, onboarding, triggers |
| Scanner | `/api/scanner/` | scan (multipart image), history, detail |
| Diary | `/api/diary/` | entries CRUD, daily/weekly summary, health log + week |
| Recipes | `/api/recipes/` | list with `?local_only=`, shopping-list, from-fridge |
| Insights | `/api/insights/` | weekly correlations, streak, glycemic, water |
| Docs | `/api/` | schema, docs, redoc |

---

## Environment variables

| Variable | Required | Purpose |
|----------|----------|---------|
| `SECRET_KEY` | Yes (prod) | Django secret key (50+ random chars) |
| `DJANGO_SETTINGS_MODULE` | No | Defaults to `config.settings.development` |
| `DATABASE_URL` | Prod | PostgreSQL URL. SQLite fallback in dev |
| `ALLOWED_HOSTS` | Prod | Comma-separated |
| `CORS_ALLOWED_ORIGINS` | No | Comma-separated, no spaces |
| `ANTHROPIC_API_KEY` | Scanner | Used by `apps/scanner/services.py` |
| `CLOUDINARY_URL` | Optional | If set, uploaded images go to Cloudinary |

See [`.env.example`](./.env.example) for the annotated list.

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

## Deploy (Railway)

Target platform is Railway with a PostgreSQL plugin. The build runs
`pip install -r requirements/production.txt`; the start command lives
in [`Procfile`](./Procfile)
(`gunicorn config.wsgi:application --workers 2 --bind 0.0.0.0:$PORT`).

Required env vars on the Railway service:

- `SECRET_KEY` — generate locally:
  `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`
- `DJANGO_SETTINGS_MODULE=config.settings.production`
- `ALLOWED_HOSTS` — your Railway domain (no protocol, no trailing slash)
- `ANTHROPIC_API_KEY`
- `DATABASE_URL` — injected automatically by the Postgres plugin

Optional: `CORS_ALLOWED_ORIGINS`, `CLOUDINARY_URL`.

After every deploy that ships a new migration:

```bash
python manage.py migrate
```

Production settings turn on `SECURE_SSL_REDIRECT`, HSTS with preload,
secure cookies, `X_FRAME_OPTIONS=DENY`, content-type nosniff, XSS
filter, and WhiteNoise for static files. Verify with:

```bash
DJANGO_SETTINGS_MODULE=config.settings.production python manage.py check --deploy
```

In production set a Redis or Memcached `CACHES` backend so DRF
throttling counters are shared across gunicorn workers — the default
`LocMemCache` is per-process and will under-count limits.

---

## More

- [`CLAUDE.md`](./CLAUDE.md) — architecture conventions, endpoint
  inventory, do-not list.
- [`.env.example`](./.env.example) — every environment variable
  annotated.
