# Deploy — Railway

The backend is built to run on [Railway](https://railway.app/) with
PostgreSQL. Other targets work too (Render, Fly.io, Heroku) — anything
that runs `gunicorn` and exposes `$PORT` will do. This guide covers
Railway.

---

## One-time setup

### 1. Create the Railway project

1. New Project → Deploy from GitHub repo → pick `wavival/root-back`.
2. Add a **PostgreSQL** database service in the same project. Railway
   auto-injects `DATABASE_URL` into the web service.

### 2. Environment variables (Railway dashboard)

Required:

| Variable | Value |
|----------|-------|
| `SECRET_KEY` | 50+ random chars. Generate locally with `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` |
| `DJANGO_SETTINGS_MODULE` | `config.settings.production` |
| `ALLOWED_HOSTS` | Your Railway domain, e.g. `root-back-production.up.railway.app` (no protocol, no trailing slash) |
| `DATABASE_URL` | Auto-injected by the PostgreSQL plugin |
| `ANTHROPIC_API_KEY` | Your real key. Required for `POST /api/scanner/scan/`. |

Optional:

| Variable | Value |
|----------|-------|
| `CORS_ALLOWED_ORIGINS` | Comma-separated frontend origins, e.g. `https://root.app,https://www.root.app` |
| `CLOUDINARY_URL` | If you want uploaded scan images on Cloudinary instead of ephemeral local disk |

**Never** commit any of these values. `.env` is gitignored; only
`.env.example` is in the repo.

### 3. Build & run commands

Railway should pick these up automatically:

- Build: `pip install -r requirements/production.txt`
- Start: defined in [`Procfile`](./Procfile) — `web: gunicorn config.wsgi:application --workers 2 --bind 0.0.0.0:$PORT`

### 4. Migrations

Run once after the first deploy and after every subsequent deploy that
includes a new migration. From the Railway shell:

```bash
python manage.py migrate
```

Or set it as a release/deploy command in the Railway service config.

### 5. Superuser

```bash
python manage.py createsuperuser
```

### 6. Sanity check

```bash
python manage.py check --deploy
```

Should print no warnings when `DJANGO_SETTINGS_MODULE=config.settings.production`.

---

## What production settings turn on

From `config/settings/production.py`:

- `DEBUG = False`
- `SECURE_SSL_REDIRECT = True` — forces HTTPS
- `SECURE_HSTS_SECONDS = 31_536_000` (1 year) + `INCLUDE_SUBDOMAINS`
- `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`
- `SECURE_CONTENT_TYPE_NOSNIFF`, `SECURE_BROWSER_XSS_FILTER`,
  `X_FRAME_OPTIONS = "DENY"`
- WhiteNoise serves static files with `CompressedManifestStaticFilesStorage`.

Throttling (from `base.py`) is enforced everywhere:
- Anonymous: 20 requests/hour per IP
- Authenticated: 200 requests/hour per user

In production set up a Redis or Memcached `CACHES` backend — the default
`LocMemCache` is per-process and won't share state across gunicorn workers.

---

## Health check

There is no dedicated health-check endpoint yet. Easiest probe is
`GET /admin/login/` — returns 200 with a login form. If that's not
acceptable for your load balancer, add a tiny view in `config/urls.py`:

```python
path("healthz/", lambda r: HttpResponse("ok"))
```

---

## Updating prod

```bash
git push origin main
```

Railway auto-deploys on push to the configured branch. After deploy,
manually run `python manage.py migrate` if new migrations shipped.

---

## Rolling back

In the Railway dashboard → Deployments → pick a previous successful
build → "Redeploy". DB migrations are not rolled back automatically;
keep them backwards-compatible (additive columns, no destructive
renames in a single deploy).
