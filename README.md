<h1 align="left">
  <img src="assets/logo.png" width="48px" valign="middle" alt="Root logo">
  Root — Nutrition API
</h1>

![Main banner](assets/main-banner.png)

[![Live Demo](https://img.shields.io/badge/Live_Demo-root.up.railway.app-407bff?style=for-the-badge&logo=railway&logoColor=white)](https://root.up.railway.app)
[![API Docs](https://img.shields.io/badge/API_Docs-Swagger_UI-407bff?style=for-the-badge&logo=swagger&logoColor=white)](https://root.up.railway.app/api/schema/swagger/)
[![Frontend Repo](https://img.shields.io/badge/Frontend_Repo-root--web-407bff?style=for-the-badge&logo=github&logoColor=white)](https://github.com/wavival/root-web)

Backend API for **Root**, a nutrition PWA built for people with celiac disease, diabetes, and/or lactose intolerance. Root helps users scan food labels, log meals, discover safe recipes, and track weekly nutritional progress — all tailored to their specific dietary conditions.

## Table of Contents

1. [Tech Stack](#tech-stack)
2. [Features](#features)
3. [Quick Start](#quick-start)
4. [Environment Variables](#environment-variables)
5. [API Reference](#api-reference)
6. [Database](#database)
7. [Testing](#testing)
8. [Development](#development)
9. [Deployment](#deployment)
10. [License](#license)
11. [Contact](#contact)

## Tech Stack

| Layer | Technology |
| --- | --- |
| **Language** | Python 3.12 |
| **Framework** | Django 5.1 + Django REST Framework 3.15 |
| **Database** | PostgreSQL (production) / SQLite (local development) |
| **Authentication** | JSON Web Tokens via `djangorestframework-simplejwt` |
| **AI** | Claude API via official Anthropic SDK |
| **Image Storage** | Cloudinary via `django-cloudinary-storage` |
| **API Documentation** | OpenAPI 3 + Swagger UI via `drf-spectacular` |
| **Rate Limiting** | Django REST Framework throttling (per-user, per-scope) |
| **Brute-force Protection** | `django-axes` (5 failures / 10 min per IP) |
| **Static Files** | WhiteNoise with manifest-based caching |
| **WSGI Server** | Gunicorn |
| **CORS** | `django-cors-headers` |
| **Environment Config** | `django-environ` + environment variables |
| **Deployment** | Railway |

## Features

- **Food label scanning**: Users upload a photo of a product label; Claude analyzes it and returns a safety verdict, risk level, cross-contamination warnings, and the list of problematic ingredients for each dietary condition.
- **Meal diary**: Log breakfast, lunch, dinner, and snacks by date. Each entry tracks calories, protein, carbs, fat, and fiber. Daily and weekly summaries are computed automatically.
- **Curated recipe library**: Recipes are filtered in real time by the user's dietary restrictions, fitness goal, and ingredient availability. Users can favorite recipes and generate a shopping list from them.
- **Daily health log**: Track skin status, blood glucose, and energy level alongside nutrition data. Diabetic users get an average glucose view across the week.
- **Weekly insights**: Nutritional averages, calorie target adherence, logging streaks, and glycemic load data (diabetic users only).
- **Water intake tracker**: Log daily glasses and track progress toward the 8-glass goal.
- **TDEE & calorie targets**: Calculated with the Mifflin-St Jeor equation using weight, height, age, and activity level. Adjusted per fitness goal (reduce fat / build muscle / maintain).
- **Security**: JWT authentication with refresh token rotation and blacklisting, brute-force login protection (axes), production HSTS + SSL headers, and per-endpoint rate limiting.

## Quick Start

### Prerequisites

- Python 3.12
- PostgreSQL 13+ (or use SQLite for local development — no setup needed)
- pip and virtual environment (`venv`)
- Git

### Clone and Install

```bash
git clone https://github.com/wavival/root-back.git
cd root-back
python3.12 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements/development.txt
```

### Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your secrets (see [Environment Variables](#environment-variables) below). In development, `DATABASE_URL` is optional — the project falls back to SQLite automatically.

### Migrate and Create Superuser

```bash
python manage.py migrate
python manage.py createsuperuser  # optional
```

### Seed Recipes (optional)

```bash
python manage.py seed_recipes
```

### Run the Development Server

```bash
python manage.py runserver
```

The API is available at `http://127.0.0.1:8000/api/`.  
Swagger UI is at `http://127.0.0.1:8000/api/schema/swagger/`.  
ReDoc is at `http://127.0.0.1:8000/api/schema/redoc/`.

## Environment Variables

| Variable | Required | Description | Example |
| --- | --- | --- | --- |
| `SECRET_KEY` | Yes | Django secret key for signing sessions and tokens | `"your-secret-key-min-50-chars"` |
| `DJANGO_SETTINGS_MODULE` | No | Defaults to `config.settings.development` | `config.settings.production` |
| `DEBUG` | No | Always `False` in production | `False` |
| `DATABASE_URL` | Prod / optional in dev | PostgreSQL connection string; falls back to SQLite in dev | `postgres://user:pass@localhost/root_db` |
| `ALLOWED_HOSTS` | Prod only | Comma-separated list of allowed hostnames | `"root.up.railway.app,yourdomain.com"` |
| `CORS_ALLOWED_ORIGINS` | No | Frontend origins allowed to call this API | `"http://localhost:5173,https://yourdomain.com"` |
| `ANTHROPIC_API_KEY` | Phase 1 | API key for Claude label scanning | From console.anthropic.com |
| `CLOUDINARY_URL` | Phase 1 | Cloudinary connection URL for image storage | `cloudinary://key:secret@cloud_name` |

For a complete list with defaults and type hints, see [`.env.example`](.env.example).

## API Reference

All endpoints are prefixed with `/api/`. Authenticated endpoints require:

```http
Authorization: Bearer <access_token>
```

Interactive documentation is available at `/api/schema/swagger/` (Swagger UI) and `/api/schema/redoc/` (ReDoc). The raw OpenAPI 3 schema is at `/api/schema/`.

All responses follow a consistent envelope:

```json
// Success
{ "data": { ... }, "message": "Human-readable message" }

// Error
{ "error": "Error title", "detail": { ... } }
```

---

### Auth — `/api/auth/`

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| `POST` | `/auth/register/` | No | Register a new user; returns access + refresh tokens |
| `POST` | `/auth/login/` | No | Authenticate with email and password (axes-protected) |
| `POST` | `/auth/refresh/` | No | Rotate refresh token (previous is blacklisted) |
| `POST` | `/auth/logout/` | Yes | Blacklist the current refresh token |
| `GET` | `/auth/me/` | Yes | Get the authenticated user's profile |
| `PATCH` | `/auth/profile/` | Yes | Partial profile update; recalculates TDEE if relevant fields change |
| `POST` | `/auth/onboarding/` | Yes | Complete onboarding; sets TDEE and daily calorie target |
| `GET` | `/auth/triggers/` | Yes | List user's ingredient triggers |
| `POST` | `/auth/triggers/` | Yes | Add an ingredient trigger |
| `DELETE` | `/auth/triggers/<id>/` | Yes | Delete an ingredient trigger |

#### Register

**Request** (`POST /auth/register/`):
```json
{
  "email": "user@example.com",
  "name": "Ada Lovelace",
  "password": "StrongPassword123!"
}
```

**Response** (`201 Created`):
```json
{
  "data": {
    "access": "<jwt_token>",
    "refresh": "<jwt_token>",
    "user": {
      "id": 1,
      "email": "user@example.com",
      "name": "Ada Lovelace",
      "date_joined": "2026-05-12T12:00:00Z"
    }
  },
  "message": "Cuenta creada exitosamente."
}
```

**Errors**: `400` — duplicate email or password validation failure.

#### Login

**Request** (`POST /auth/login/`):
```json
{
  "email": "user@example.com",
  "password": "StrongPassword123!"
}
```

**Response** (`200 OK`):
```json
{
  "data": {
    "access": "<jwt_token>",
    "refresh": "<jwt_token>",
    "user": { ... }
  },
  "message": "Inicio de sesión exitoso."
}
```

**Errors**: `401` — invalid credentials. `403` — account locked after 5 failed attempts.

---

### Scanner — `/api/scanner/`

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| `POST` | `/scanner/analyze/` | Yes | Upload a label image (base64); Claude returns verdict, risk level, and ingredient analysis |
| `GET` | `/scanner/history/` | Yes | List scan history (paginated, 10/page) |
| `GET` | `/scanner/history/<id>/` | Yes | Get a single scan entry |
| `DELETE` | `/scanner/history/<id>/` | Yes | Delete a scan entry |

**Free tier**: 10 scans/day. Pro users: unlimited.

**Analyze request** (`POST /scanner/analyze/`):
```json
{
  "image_base64": "<base64-encoded-image>",
  "media_type": "image/jpeg"
}
```

**Analyze response** (`201 Created`):
```json
{
  "data": {
    "id": 42,
    "product_name": "Galletas de avena",
    "verdict": "no",
    "risk_level": "contains",
    "cross_contamination_warning": true,
    "analysis_text": "Este producto contiene gluten...",
    "triggered_conditions": ["celiac"],
    "hidden_ingredients": ["avena"],
    "created_at": "2026-05-12T14:00:00Z"
  },
  "message": "Análisis completado."
}
```

---

### Diary — `/api/diary/`

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/diary/` | Yes | Get or create the day log for a given date (`?date=YYYY-MM-DD`) |
| `POST` | `/diary/entries/` | Yes | Add a meal entry to a day log |
| `GET` | `/diary/entries/<id>/` | Yes | Get a single meal entry |
| `PATCH` | `/diary/entries/<id>/` | Yes | Update a meal entry |
| `DELETE` | `/diary/entries/<id>/` | Yes | Delete a meal entry |
| `GET` | `/diary/week/` | Yes | Last 7 days — daily totals and entry counts |
| `GET` | `/diary/health/` | Yes | Get or create daily health log for a date |
| `POST` | `/diary/health/` | Yes | Create/update health log (skin, glucose, energy) |
| `GET` | `/diary/health/week/` | Yes | Last 7 days of health data |

---

### Recipes — `/api/recipes/`

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/recipes/` | Yes | List recipes with filters (paginated, 12/page) |
| `GET` | `/recipes/<id>/` | Yes | Get a single recipe |
| `POST` | `/recipes/<id>/favorite/` | Yes | Add recipe to favorites |
| `DELETE` | `/recipes/<id>/favorite/` | Yes | Remove recipe from favorites |
| `GET` | `/recipes/shopping-list/` | Yes | Generate shopping list from favorites + recent meals |

**Recipe filter query params**: `meal_type`, `min_protein`, `max_prep`, `difficulty`, `bajo_ig`, `favorites`, `local_only`.

---

### Offline Sync — `/api/sync/`

The frontend buffers create operations (scans, diary entries, recipe favorites)
while offline. When connectivity returns, it drains its queue through the
batch endpoint below. Each operation carries a client-generated
`idempotency_key` (UUID v4) so replays return the original entity instead of
duplicating writes.

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| `POST` | `/sync/batch/` | Yes | Drain offline queue (FIFO, idempotent). Returns `synced` + `failed` lists. |

The same `idempotency_key` is accepted directly on `POST /api/scanner/analyze/`,
`POST /api/diary/entries/`, and `POST /api/recipes/{id}/favorite/`, so the
client can choose between one-at-a-time online posts and a batch drain.

See [`docs/API.md`](docs/API.md#offline-sync) for request/response examples
and [`CLAUDE.md`](CLAUDE.md#offline-first-sync) for architecture notes.

---

### Insights — `/api/insights/`

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/insights/weekly/` | Yes | Weekly nutrition averages, target adherence, alerts |
| `GET` | `/insights/streak/` | Yes | Current logging streak (days) |
| `GET` | `/insights/glycemic/` | Yes | Glycemic load data — diabetic users only (`403` otherwise) |
| `GET` | `/insights/water/` | Yes | Today's water log (glasses + goal progress) |
| `PATCH` | `/insights/water/` | Yes | Update glasses count for today |
| `GET` | `/insights/shopping-list/` | Yes | Shopping list based on nutrition insights |

## Database

### User

Email is the unique identifier and login field (no username).

| Field | Type | Notes |
| --- | --- | --- |
| `id` | BigAutoField | Primary key |
| `email` | EmailField | Unique; used as `USERNAME_FIELD` |
| `name` | CharField(150) | Required |
| `password` | PasswordField | Hashed with Django's PBKDF2 |
| `is_celiaca` | BooleanField | Default: False |
| `is_diabetica` | BooleanField | Default: False |
| `is_lactosa` | BooleanField | Default: False |
| `fit_goal` | CharField | Choices: `none` / `reduce_fat` / `build_muscle` / `maintain` |
| `weight_kg` | FloatField | Nullable |
| `height_cm` | FloatField | Nullable |
| `age` | IntegerField | Nullable |
| `activity_level` | CharField | Choices: `sedentary` / `light` / `moderate` / `active` / `very_active` |
| `tdee_kcal` | IntegerField | Nullable; calculated by Mifflin-St Jeor |
| `daily_calorie_target` | IntegerField | Nullable; adjusted per `fit_goal` |
| `is_pro` | BooleanField | Default: False |
| `prefer_local_ingredients` | BooleanField | Default: False |
| `onboarding_complete` | BooleanField | Default: False |
| `is_active` | BooleanField | Default: True |
| `is_staff` | BooleanField | Default: False |
| `date_joined` | DateTimeField | Auto-set on creation |

### UserTrigger

Personal ingredient-to-condition associations (e.g. "oats → celiac").

| Field | Type | Notes |
| --- | --- | --- |
| `id` | BigAutoField | Primary key |
| `user` | FK → User | Cascade on delete |
| `ingredient_name` | CharField(200) | |
| `condition` | CharField | Choices: `celiac` / `diabetes` / `lactose` / `da` |
| `confirmed` | BooleanField | Default: True |
| `notes` | TextField | Blank |
| `created_at` | DateTimeField | Auto-set |

- Unique together: `[user, ingredient_name, condition]`
- Default ordering: `ingredient_name`

### ScanEntry

Result of a single food label scan.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | BigAutoField | Primary key |
| `user` | FK → User | Cascade on delete |
| `product_name` | CharField(255) | |
| `verdict` | CharField | Choices: `ok` / `caution` / `no` / `unknown` |
| `risk_level` | CharField | Choices: `safe` / `trace_risk` / `contains` / `unknown` |
| `cross_contamination_warning` | BooleanField | Default: False |
| `analysis_text` | TextField | Full AI analysis |
| `thumbnail_url` | URLField | Blank |
| `triggered_conditions` | JSONField | List of triggered conditions |
| `hidden_ingredients` | JSONField | List of problematic ingredients found |
| `tokens_used` | IntegerField | Nullable; Claude tokens consumed |
| `created_at` | DateTimeField | Auto-set |

- Default ordering: `-created_at`

### DayLog

One log per user per date; aggregates meal entries.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | BigAutoField | Primary key |
| `user` | FK → User | Cascade on delete |
| `date` | DateField | |

- Unique together: `[user, date]`
- Computed properties: `total_calories`, `total_protein`, `total_carbs`, `total_fat`, `total_fiber`

### MealEntry

A single food item logged within a DayLog.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | BigAutoField | Primary key |
| `day_log` | FK → DayLog | Cascade on delete |
| `meal_type` | CharField | Choices: `breakfast` / `lunch` / `dinner` / `snack` |
| `food_name` | CharField(255) | |
| `estimated_calories` | PositiveIntegerField | Nullable |
| `protein_g` | DecimalField(6,1) | Nullable |
| `carbs_g` | DecimalField(6,1) | Nullable |
| `fat_g` | DecimalField(6,1) | Nullable |
| `fiber_g` | DecimalField(6,1) | Nullable |
| `recipe` | FK → Recipe | SET_NULL; nullable |
| `notes` | TextField | Blank |

- Default ordering: `meal_type`

### DailyHealthLog

Optional daily health tracking alongside nutrition.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | BigAutoField | Primary key |
| `user` | FK → User | Cascade on delete |
| `date` | DateField | |
| `skin_status` | CharField | Choices: `clear` / `mild` / `moderate` / `severe`; nullable |
| `glucose_mg_dl` | DecimalField(5,1) | Nullable |
| `energy_level` | IntegerField | 1–5 scale; nullable |
| `notes` | TextField | Blank |
| `created_at` | DateTimeField | Auto-set |
| `updated_at` | DateTimeField | Auto-updated |

- Unique together: `[user, date]`
- Default ordering: `-date`

### Recipe

Curated recipe with full nutritional data and dietary flags.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | BigAutoField | Primary key |
| `name` | CharField(255) | |
| `description` | TextField | Blank |
| `meal_type` | CharField | Choices: `breakfast` / `lunch` / `dinner` / `snack` |
| `prep_time_min` | PositiveIntegerField | |
| `difficulty` | CharField | Choices: `easy` / `medium` |
| `calories` | PositiveIntegerField | |
| `protein_g` | DecimalField(6,1) | |
| `carbs_g` | DecimalField(6,1) | |
| `fat_g` | DecimalField(6,1) | |
| `fiber_g` | DecimalField(6,1) | |
| `is_sin_tacc` | BooleanField | Gluten-free; default True |
| `is_sin_lactosa` | BooleanField | Lactose-free; default True |
| `is_sin_azucar` | BooleanField | No added sugar; default True |
| `is_bajo_ig` | BooleanField | Low glycemic index; default True |
| `ingredients` | JSONField | Non-empty list |
| `steps` | JSONField | Non-empty list |
| `image_url` | URLField | Nullable |
| `is_published` | BooleanField | Default: True |
| `requires_specialty_ingredients` | BooleanField | Default: False |
| `created_at` | DateTimeField | Auto-set |

- Default ordering: `name`

### RecipeFavorite

User–recipe many-to-many through table.

| Field | Type | Notes |
| --- | --- | --- |
| `user` | FK → User | Cascade on delete |
| `recipe` | FK → Recipe | Cascade on delete |

- Unique together: `[user, recipe]`

### WaterLog

Daily water intake tracking.

| Field | Type | Notes |
| --- | --- | --- |
| `id` | BigAutoField | Primary key |
| `user` | FK → User | Cascade on delete |
| `date` | DateField | |
| `glasses` | PositiveSmallIntegerField | Default: 0 |

- Unique together: `[user, date]`
- Default ordering: `-date`
- Computed properties: `goal_reached` (≥ 8 glasses), `percentage`

## Testing

The test suite covers authentication, API endpoints, permissions, and service logic. External API calls (Claude) are mocked.

### Run All Tests

```bash
python manage.py test apps/
```

### Run a Specific App

```bash
python manage.py test apps.users
python manage.py test apps.scanner
python manage.py test apps.diary
python manage.py test apps.recipes
python manage.py test apps.insights
```

### Coverage Report

```bash
pip install coverage
coverage run --source='.' manage.py test apps/
coverage report
coverage html  # outputs htmlcov/index.html
```

### What Is Tested

- **Authentication**: Registration, login, token refresh, logout, onboarding
- **Permissions**: All protected endpoints return `401` without a token
- **Input validation**: `400` responses for invalid or missing fields
- **Business logic**: TDEE calculation, calorie targets, recipe filtering, scan verdict logic
- **External services**: Anthropic API calls are mocked via `unittest.mock.patch`

## Development

### Folder Structure

```
root-back/
├── apps/
│   ├── users/          # Auth, user profile, TDEE calculation, ingredient triggers
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── utils.py    # calculate_tdee(), calculate_calorie_target()
│   │   ├── admin.py
│   │   └── tests/
│   ├── scanner/        # Food label scanning via Claude
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── services.py  # Anthropic API calls live here
│   │   └── tests/
│   ├── diary/          # Daily food log, health log, weekly summary
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── services.py
│   │   └── tests/
│   ├── recipes/        # Recipe library, favorites, shopping list
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── services.py
│   │   ├── constants.py
│   │   ├── ingredient_availability.py
│   │   ├── management/commands/seed_recipes.py
│   │   └── tests/
│   └── insights/       # Weekly analytics, streaks, glycemic data, water
│       ├── models.py
│       ├── serializers.py
│       ├── views.py
│       ├── urls.py
│       ├── services.py
│       └── tests/
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   └── production.py
│   ├── urls.py
│   └── wsgi.py
├── requirements/
│   ├── base.txt
│   ├── development.txt
│   └── production.txt
├── manage.py
├── Procfile
└── .env.example
```

### Adding a New Endpoint

1. **Pick or create an app** under `apps/`. For a new module:
   ```bash
   python manage.py startapp my_feature apps/my_feature
   ```
   Add `"apps.my_feature"` to `INSTALLED_APPS` in `config/settings/base.py`.

2. **Define your model** in `apps/my_feature/models.py` and run migrations:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Write a serializer** in `apps/my_feature/serializers.py`.

4. **Write the view** in `apps/my_feature/views.py`. Use `APIView` for simple endpoints; `ModelViewSet` only for full CRUD.

5. **Wire the URL** in `apps/my_feature/urls.py` and include it from `config/urls.py`:
   ```python
   path("api/my-feature/", include("apps.my_feature.urls")),
   ```

6. **If the view calls Claude**, put the API call in `apps/my_feature/services.py` — never in the view.

7. **Write tests** in `apps/my_feature/tests/`. Mock external calls with `unittest.mock.patch`.

### Conventions

- **Business logic** goes in `services.py` or model methods — not in views.
- **TDEE formula** always uses `calculate_tdee()` and `calculate_calorie_target()` from `apps/users/utils.py`.
- **Permissions** default to `IsAuthenticated`. Override with `AllowAny` only where necessary.
- **Responses** always use the `{"data": ..., "message": "..."}` / `{"error": ..., "detail": ...}` envelope.
- **Never use `get()` where `get_object_or_404()` belongs.**
- **Never hardcode API keys.** Always read from environment via `django-environ`.
- **Migrations** are always generated with `makemigrations`, never written by hand.

## Deployment

This project deploys on Railway via `Procfile`:

```text
web: gunicorn config.wsgi:application --workers 2 --bind 0.0.0.0:$PORT
```

### Steps

1. **Create a Railway project** and link it to this repository.

2. **Add a PostgreSQL plugin**. Railway automatically injects `DATABASE_URL`.

3. **Set environment variables** in Railway's dashboard:
   - `SECRET_KEY` — generate with:
     ```bash
     python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
     ```
   - `DJANGO_SETTINGS_MODULE=config.settings.production`
   - `DEBUG=False`
   - `ALLOWED_HOSTS` — your Railway domain + custom domains
   - `CORS_ALLOWED_ORIGINS` — your frontend URL
   - `ANTHROPIC_API_KEY` — from console.anthropic.com
   - `CLOUDINARY_URL` — from your Cloudinary dashboard

4. **Deploy.** Railway detects the `Procfile` and starts Gunicorn.

5. **Run migrations** after the first deploy:
   ```bash
   railway run python manage.py migrate
   railway run python manage.py createsuperuser
   ```

6. **Seed recipes** (optional):
   ```bash
   railway run python manage.py seed_recipes
   ```

To test production settings locally:

```bash
DJANGO_SETTINGS_MODULE=config.settings.production gunicorn config.wsgi:application --bind 127.0.0.1:8000
```

## License

Copyright 2026 Valentina Ramírez. All rights reserved.

This project and all its contents are proprietary and confidential. Unauthorized copying, modification, or distribution is strictly prohibited.

## Contact

[![Portfolio](https://img.shields.io/badge/Portfolio-wavival.dev-407bff?style=for-the-badge&logo=vercel&logoColor=white)](https://wavival.dev)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-wavival-407bff?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/wavival)
[![Instagram](https://img.shields.io/badge/Instagram-wavival-407bff?style=for-the-badge&logo=instagram&logoColor=white)](https://www.instagram.com/wavival)
[![Email](https://img.shields.io/badge/Email-wavival.dev@luminaw.co-407bff?style=for-the-badge&logo=gmail&logoColor=white)](mailto:wavival.dev@luminaw.co)
