<h1 align="left">
  <img src="assets/logo.png" width="48px" valign="middle" alt="Root logo">
  Root — Nutrition API
</h1>

![Main banner](assets/main-banner.png)

[![Live Demo](https://img.shields.io/badge/Live_Demo-root.up.railway.app-407bff?style=for-the-badge&logo=railway&logoColor=white)](https://root.up.railway.app)
[![API Docs](https://img.shields.io/badge/API_Docs-Swagger_UI-407bff?style=for-the-badge&logo=swagger&logoColor=white)](https://root.up.railway.app/api/schema/swagger/)
[![Frontend Repo](https://img.shields.io/badge/Frontend_Repo-root--web-407bff?style=for-the-badge&logo=github&logoColor=white)](https://github.com/wavival/root-web)

Backend API for **Root**, a nutrition PWA for people with celiac disease,
diabetes, and/or lactose intolerance. Users scan food labels, log meals,
discover safe recipes, and track weekly nutritional progress — all
tailored to their dietary conditions.

## Stack

- Python 3.12 · Django 5.1 · Django REST Framework 3.15
- PostgreSQL (production) · SQLite fallback (development)
- SimpleJWT — 60 min access / 7 day rotating refresh, blacklist on rotate
- Claude API (Anthropic SDK) for label analysis
- Cloudinary for image storage
- WhiteNoise + Gunicorn on Railway
- django-axes (brute-force lockout) · DRF throttling
- Ruff for lint + format

## Setup local

Pre-requisitos: Python 3.12, `pip`, Git. PostgreSQL es opcional para
desarrollo — el proyecto cae a SQLite si `DATABASE_URL` no está seteado.

```bash
# 1. Clonar
git clone https://github.com/wavival/root-back.git
cd root-back

# 2. Virtualenv
python3.12 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate

# 3. Dependencias
make install                          # pip install -r requirements/development.txt

# 4. Variables de entorno
cp .env.example .env
# Editá .env. En dev, solo SECRET_KEY tiene un default seguro;
# el resto es opcional para que la app levante.

# 5. Migrar
make migrate

# 6. (Opcional) Seed de recetas
python manage.py seed_recipes

# 7. (Opcional) Superuser para el admin
make superuser

# 8. Correr
make run
```

La API queda en `http://127.0.0.1:8000/api/`. Swagger UI en
`/api/schema/swagger/`, ReDoc en `/api/schema/redoc/`, JSON schema en
`/api/schema/`.

## Comandos útiles

| Comando            | Qué hace                                                  |
| ------------------ | --------------------------------------------------------- |
| `make install`     | Instala `requirements/development.txt`                    |
| `make run`         | `python manage.py runserver`                              |
| `make migrate`     | Aplica migraciones                                        |
| `make makemigrations` | Genera migraciones a partir de cambios de modelos     |
| `make test`        | Corre todos los tests (`python manage.py test apps/`)     |
| `make lint`        | `ruff check .`                                            |
| `make format`      | `ruff format .`                                           |
| `make lint-fix`    | Aplica autofixes de ruff + formato                        |
| `make shell`       | `shell_plus` con todos los modelos ya importados          |
| `make superuser`   | Crea superuser para el admin                              |
| `python manage.py seed_recipes` | Carga el catálogo curado de recetas         |

## Estructura del proyecto

```
apps/
├── users/      — Custom User (email login), JWT auth, TDEE, onboarding,
│                 UserTrigger
├── scanner/    — Anthropic-powered food-label analysis, rate limited
│                 a 10/día para usuarios free
├── diary/      — DayLog + MealEntry (4 meal types) + DailyHealthLog,
│                 con resumen semanal de macros
├── recipes/    — Recipe library auto-filtrada por condiciones, favorites,
│                 shopping list, comando `seed_recipes`
├── insights/   — Weekly summary, streak, glycemic data (gateado a
│                 diabéticos), water log
└── sync/       — POST /api/sync/batch/ para drenar la cola offline del
                  PWA + audit log de `PendingOperation`
config/         — settings (base/development/production), urls, wsgi/asgi
docs/           — API.md + audit reports
```

Detalles arquitectónicos en `CLAUDE.md`; referencia técnica para agentes
de AI en `AGENTS.md`; contrato público de la API en `docs/API.md`.

## Tests

`make test` corre el suite completo (~295 tests, <2 min). El proyecto
tiene cobertura por capa: `test_models.py`, `test_services.py`,
`test_views.py` para cada app. Los tests de scanner mockean el SDK de
Anthropic — nunca llaman a la API real.

## Deploy

Producción corre en **Railway**. Procfile:

```
web: gunicorn config.wsgi:application --workers 2 --bind 0.0.0.0:$PORT
```

GitHub Actions automatiza CI + deploy:

- `.github/workflows/ci.yml` — corre `ruff check`, `ruff format --check`
  y la suite de tests en cada push y PR.
- `.github/workflows/deploy.yml` — en push a `main`, reusa el workflow
  de CI y sólo despliega si pasa. Usa el Railway CLI.

Secretos requeridos (Repo → Settings → Secrets and variables → Actions):

- `RAILWAY_TOKEN` — Railway dashboard → Account Settings → Tokens
- `RAILWAY_SERVICE_ID` — Railway dashboard → tu proyecto → tu servicio →
  Settings → Service ID

Las variables de entorno de producción se setean en Railway, no en
ningún archivo del repo. Ver `.env.example` para la lista completa.

## Variables de entorno

Ver [`.env.example`](.env.example) — cada variable está documentada
inline con su descripción, dónde obtenerla y en qué ambiente es
requerida.

Resumen rápido:

| Variable                    | Requerida en   |
| --------------------------- | -------------- |
| `DJANGO_SETTINGS_MODULE`    | both           |
| `SECRET_KEY`                | production     |
| `ALLOWED_HOSTS`             | production     |
| `DATABASE_URL`              | production     |
| `ANTHROPIC_API_KEY`         | both (recom.)  |
| `CLOUDINARY_URL`            | both (recom.)  |
| `CORS_ALLOWED_ORIGINS`      | production     |
| `SECURE_SSL_REDIRECT`       | production (optional, default True) |

## License

Privado. Todos los derechos reservados — Valentina Ramírez / Lúmina W.
