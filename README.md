# root-back

Django REST API for **Root** — a nutrition PWA for people with celiac disease, diabetes, and/or lactose intolerance.

Frontend: `wavival/root-web` (React + Vite) — coming soon.

---

## Tech stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.12 |
| Framework | Django 5.1 + Django REST Framework 3.15 |
| Auth | SimpleJWT (JWT, rotating refresh tokens) |
| Database | PostgreSQL (SQLite in development) |
| AI | Anthropic API (Phase 1) |
| Storage | Cloudinary (Phase 1) |
| Deployment | Railway |

---

## Local setup

```bash
# 1. Clone
git clone https://github.com/wavival/root-back.git
cd root-back

# 2. Create virtual environment
python3.12 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements/development.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your values

# 5. Run migrations
python manage.py migrate

# 6. Create superuser (optional)
python manage.py createsuperuser

# 7. Start development server
python manage.py runserver
```

---

## API endpoints

### Auth (Phase 0)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/register/` | No | Register new user, returns tokens |
| POST | `/api/auth/login/` | No | Login with email + password, returns tokens |
| POST | `/api/auth/refresh/` | No | Refresh access token |
| POST | `/api/auth/logout/` | Yes | Blacklist refresh token |
| GET | `/api/auth/me/` | Yes | Get current user profile |
| PATCH | `/api/auth/profile/` | Yes | Partial update profile, recalculates TDEE |
| POST | `/api/auth/onboarding/` | Yes | Complete onboarding, calculate TDEE |

### Placeholder endpoints (Phase 1 / 3)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/scanner/` | Scanner — Phase 1 |
| GET | `/api/diary/` | Diary — Phase 1 |
| GET | `/api/recipes/` | Recipes — Phase 1 |
| GET | `/api/insights/` | Insights — Phase 3 |

---

## Token format

All token responses return:
```json
{
  "access": "<access_token>",
  "refresh": "<refresh_token>",
  "user": { ... }
}
```

Authenticated requests require:
```
Authorization: Bearer <access_token>
```

---

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | Yes (prod) | Django secret key |
| `DJANGO_SETTINGS_MODULE` | No | Defaults to `config.settings.development` |
| `DATABASE_URL` | No (dev) | PostgreSQL URL. Falls back to SQLite in dev |
| `ALLOWED_HOSTS` | Prod only | Comma-separated list |
| `CORS_ALLOWED_ORIGINS` | No | Comma-separated allowed origins |
| `ANTHROPIC_API_KEY` | Phase 1 | Anthropic API key |
| `CLOUDINARY_URL` | Phase 1 | Cloudinary connection URL |

---

## Running tests

```bash
python manage.py test apps/
```
