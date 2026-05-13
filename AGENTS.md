# AGENTS.md — Root Backend

## What this project is

Root is a nutrition PWA backend built with Django + DRF + PostgreSQL.
Target users: people with celiac disease, diabetes, and/or lactose intolerance.
This repo is the API only. Frontend lives in `wavival/root-web`.

Your role: extend the MVP without breaking the current system.

## Stack

- Python 3.12
- Django 5.1 + Django REST Framework
- PostgreSQL (SQLite in dev)
- SimpleJWT
- django-environ
- django-cors-headers
- Gunicorn + WhiteNoise
- Railway

Planned:
- Anthropic API (scanner)
- Cloudinary (images)

## Current state

Already implemented and stable:

- Custom User model (email login)
- Register
- Login (JWT)
- Refresh token
- Logout (blacklist)
- `/me` endpoint
- Profile update
- Nutritional onboarding
- Conditions (celiac, diabetes, lactose)
- Physical data (weight, height, age, activity)
- Fitness goals
- TDEE calculation
- Calorie target calculation
- Django admin
- Base tests

Do not break any of this.

## Existing apps

All apps are inside `apps/`.

- users — implemented
- scanner — placeholder
- diary — placeholder
- recipes — placeholder
- insights — placeholder
- sync — offline-first batch sync (`/api/sync/batch/`) + per-model
  `idempotency_key`. Idempotency lives in `apps/<app>/services.py`; the
  `sync` app only dispatches and audits. See `CLAUDE.md` for details.

## Objective

Build missing features in phases.

### Phase 1 (priority)

1. diary
- meal/food model
- relation to user
- CRUD endpoints

2. scanner (base)
- endpoint to receive input (image or text)
- prepare structure for AI integration

### Phase 2

- recipes
- API improvements

### Phase 3

- insights (analytics)

## Rules

- Do not break existing endpoints
- Do not change auth system
- Do not remove tests
- Do not overengineer
- Keep code simple and consistent with Django + DRF
- Use services or utils for logic, not views

## Workflow

Always:

1. Analyze the repo
2. Explain the plan before coding
3. Implement one feature at a time
4. Add or update tests
5. Verify nothing breaks

## Do not

- Do not implement everything at once
- Do not invent features outside scope
- Do not refactor the whole project
- Do not add unnecessary dependencies

## Execution style

Example:

"I will implement the diary model with user relation and CRUD endpoints"

Then:
- models
- migrations
- serializers
- views
- urls

## Priority

1. Correct backend functionality
2. Then improvements

## Start point

Start with:
diary