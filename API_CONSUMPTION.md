# API consumption guide — frontend integration

Aimed at the React/Vite frontend (`wavival/root-web`). For full schemas
of every request and response, open `/api/docs/` (Swagger UI) or
`/api/redoc/`.

---

## Base URL

- Dev: `http://localhost:8000`
- Prod: your Railway domain

All routes live under `/api/`.

---

## Response envelope

Every endpoint returns one of these shapes:

```jsonc
// Success
{ "data": <payload-or-null>, "message": "Human readable summary." }

// Error
{ "error": "Short slug", "detail": "Human readable explanation." }
```

HTTP status codes follow the usual contract: `200`, `201`, `400`,
`401`, `403`, `404`, `502`.

---

## Auth flow

1. **Register** or **Login** to get tokens:

   ```http
   POST /api/auth/register/
   Content-Type: application/json

   { "email": "v@example.com", "name": "Valentina", "password": "secret12+" }
   ```

   ```jsonc
   201 Created
   {
     "access":  "eyJ…",
     "refresh": "eyJ…",
     "user":    { /* full profile */ }
   }
   ```

   `login/` works the same but takes `email` + `password`.

2. **Authenticate** every subsequent request:

   ```http
   Authorization: Bearer <access>
   ```

3. **Refresh** the access token before it expires (60-minute lifetime):

   ```http
   POST /api/auth/refresh/
   { "refresh": "<refresh>" }
   ```

   Returns a new `access` (and a new `refresh`, because rotation is on).
   Store the new refresh — the old one is blacklisted after rotation.

4. **Logout**:

   ```http
   POST /api/auth/logout/
   Authorization: Bearer <access>
   { "refresh": "<refresh>" }
   ```

Refresh token lifetime: **7 days**. After that the user must log in
again.

---

## Onboarding flow

Right after register:

```http
POST /api/auth/onboarding/
Authorization: Bearer <access>

{
  "weight_kg": 60,
  "height_cm": 165,
  "age": 30,
  "activity_level": "sedentary",
  "fit_goal": "maintain",
  "is_celiaca": true,
  "is_diabetica": false,
  "is_lactosa": false
}
```

Sets `onboarding_complete=true` and computes `tdee_kcal` +
`daily_calorie_target` server-side via Mifflin-St Jeor.

To later toggle the local-ingredients preference or update macros:

```http
PATCH /api/auth/profile/
{ "prefer_local_ingredients": true, "weight_kg": 58 }
```

---

## Scanner (food labels)

Upload an image of a nutrition label; the server calls Anthropic's
Claude vision and returns parsed nutrition + risk flags.

```http
POST /api/scanner/scan/
Authorization: Bearer <access>
Content-Type: multipart/form-data

image=@photo.jpg
```

Constraints enforced server-side:
- Max **5 MiB**.
- MIME type ∈ `image/jpeg | image/png | image/webp`.
- 30-second timeout on the Claude call.

`data` includes: `kcal`, macros, `contains_gluten`, `contains_lactose`,
`risk_level` (`safe | trace_risk | contains | unknown`),
`cross_contamination_warning`, `triggered_conditions` (list of
`celiac | diabetes | lactose`), and `hidden_ingredients`.

**Trigger-aware safety net**: any ingredient the user has registered
via `POST /api/auth/triggers/` is matched against the parsed text
(case-insensitive substring) — if found, `risk_level` is forced to
`"contains"` even if Claude said safe.

Other endpoints:
- `GET /api/scanner/history/` — list user's scans (newest first).
- `GET /api/scanner/<id>/` — detail.
- `DELETE /api/scanner/<id>/` — delete own scan.

---

## Diary (food log)

```http
POST /api/diary/entries/
{
  "name": "Yogur",
  "meal_type": "snack",            // breakfast | lunch | dinner | snack
  "date": "2026-05-12",
  "kcal": 120,
  "protein_g": 5
}
```

Or create from an existing scan — nutrition is auto-copied:

```http
POST /api/diary/entries/
{ "meal_type": "snack", "date": "2026-05-12", "scan_entry": 42 }
```

List with filters: `GET /api/diary/entries/?date=2026-05-12&meal_type=snack`.

Daily totals: `GET /api/diary/summary/?date=2026-05-12` returns
`totals`, `daily_calorie_target`, and entries grouped by meal type.

Weekly totals: `GET /api/diary/summary/week/?end_date=2026-05-12`.

### Symptom diary (DailyHealthLog)

Upsert per-day record of skin, glucose, energy, free-text notes:

```http
POST /api/diary/health/
{
  "date": "2026-05-12",            // optional; defaults to today
  "skin_status": "mild",           // clear | mild | moderate | severe
  "glucose_mg_dl": "110.5",
  "energy_level": 4,               // 1..5
  "notes": "Slept 7h"
}
```

GET the day: `GET /api/diary/health/?date=2026-05-12` — returns `null`
in `data` if no log exists yet for that day.

Week: `GET /api/diary/health/week/?end_date=2026-05-12`. When the user
has `is_diabetica=true`, the response also contains a `glucose_avg`
(decimal, 1 fractional digit).

---

## Recipes

List: `GET /api/recipes/?local_only=true` — respects the user's
`prefer_local_ingredients` silently if no `local_only` is passed.

Shopping list (from favorited recipes):

```http
GET /api/recipes/shopping-list/
```

Returns deduplicated ingredients grouped by category
(`produce`, `dairy`, `bakery`, `grains`, `meat`, `pantry`, `other`).
When two favorites share an ingredient with the same unit, quantities
are summed.

**What's in my fridge:**

```http
POST /api/recipes/from-fridge/
{ "ingredients": ["tomato", "pasta", "olive oil", "salt"] }
```

Returns recipes where every required ingredient is a case-insensitive
substring of at least one fridge item. The `match_count` field
reflects how many recipes qualified.

---

## Insights

- `GET /api/insights/weekly/` — 7-day macros, per-day breakdown,
  `summary` averages, and `alerts` (e.g. `protein_low`, `fiber_low`).
  Diabetic users also get a `skin_correlation` alert listing the top
  foods on flare days when there are 2+ days of `moderate`/`severe`
  skin status.
- `GET /api/insights/streak/` — consecutive days from today backwards
  with at least one MealEntry.
- `GET /api/insights/glycemic/` — diabetic users only (403 otherwise).
  Estimated glycemic load = `carbs_g * 60 / 100`. Informational, not
  medical.
- `GET|PATCH /api/insights/water/` — today's water log,
  `glasses` clamped to `0..8`. PATCH body: `{ "glasses": 5 }`.

---

## Triggers (user-specific allergen list)

```http
POST /api/auth/triggers/
{ "ingredient_name": "leche en polvo", "condition": "lactose" }
```

Conditions: `celiac | diabetes | lactose`. The combination
`(user, ingredient_name, condition)` is unique — duplicates return 400.
GET to list, DELETE `/<id>/` to remove.

These directly affect Scanner behavior: every confirmed trigger is
injected into Claude's prompt **and** post-processed deterministically.

---

## Errors

Common shapes:

| Code | Example body |
|------|--------------|
| 400 | `{"error": "Invalid data", "detail": {"email": ["Already exists."]}}` |
| 401 | `{"detail": "Authentication credentials were not provided."}` (DRF default) |
| 403 | `{"error": "Diabetic users only", "detail": "Módulo exclusivo para usuarios con diabetes."}` |
| 404 | DRF default `{"detail": "Not found."}` |
| 502 | `{"error": "Scanner failed", "detail": "ANTHROPIC_API_KEY is not configured."}` |

---

## Throttling

Global limits (enforced via DRF):

- Anonymous (no token): **20 requests/hour per IP**.
- Authenticated: **200 requests/hour per user**.

When exceeded, the response is `429 Too Many Requests` with a
`Retry-After` header.

---

## Quick reference: schema docs

- `GET /api/schema/` — raw OpenAPI 3 (YAML by default, JSON with
  `?format=json`).
- `GET /api/docs/` — Swagger UI (try endpoints interactively).
- `GET /api/redoc/` — ReDoc alternative.

For codegen, point your OpenAPI client generator at `/api/schema/?format=json`.
