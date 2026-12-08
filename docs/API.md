# API Reference — OKroot Backend

Base URL: `https://app.okroot.co/api`

## Authentication

All endpoints require a JWT Bearer token unless marked **Public**.

```
Authorization: Bearer <access_token>
```

**Token lifetimes:** Access = 60 min, Refresh = 7 days (rotating, blacklisted after rotation).

**Error responses** follow a consistent envelope:

```json
{"error": "...", "detail": "..."}
```

DRF returns **403** (not 401) when the token is missing or invalid, to avoid leaking endpoint existence.

---

## Auth — `/api/auth/`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/register/` | Public | Register. Returns `{access, refresh, user}` |
| POST | `/confirm-email/` | Public | Confirm email with `{uid, token}` |
| POST | `/login/` | Public | Login. Returns `{access, refresh, user, account_reactivated}` (`account_reactivated` is true when the sign-in cancelled a pending deletion; Google and Apple return it too) |
| POST | `/google/` | Public | Verify `{credential}` from Google (web or native client) and return `{access, refresh, user}` |
| POST | `/apple/` | Public | Verify `{identity_token, nonce, name?, authorization_code?}` from Sign in with Apple and return `{access, refresh, user}`. `authorization_code` is exchanged for an Apple refresh token (stored encrypted) so the grant can be revoked when the account is deleted. `nonce` is the raw nonce the client generated; the token must carry it or its SHA-256 hex. Users are matched by Apple `sub`, then by verified email on first sign-in. |
| POST | `/refresh/` | Public | Refresh access token. Body: `{refresh}` |
| POST | `/logout/` | Yes | Blacklist refresh token. Body: `{refresh}` |
| POST | `/password-reset/` | Public | Request reset email. Body: `{email}` |
| POST | `/password-reset-confirm/` | Public | Apply reset. Body: `{uid, token, new_password}` |
| GET | `/me/` | Yes | Current user profile. `has_password` is false for Google/Apple accounts that have not set one |
| POST | `/set-password/` | Yes | First password for a Google/Apple account. Body: `{password}`. 409 if the account already has one |
| POST | `/delete-account/` | Yes | Schedule deletion. Body: `{password}`. 202 `{deletion_scheduled_for}`; 403 wrong password; 503 if the Stripe renewal could not be cancelled. Ends every session; signing in again before the date cancels it |
| PATCH | `/profile/` | Yes | Update profile (recalculates TDEE if needed) |
| POST | `/onboarding/` | Yes | Complete nutritional onboarding |
| GET | `/triggers/` | Yes | List user triggers |
| POST | `/triggers/` | Yes | Create trigger. Body: `{ingredient_name, condition, notes?}` |
| DELETE | `/triggers/<pk>/` | Yes | Delete trigger |

---

## Scanner — `/api/scanner/`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/analyze/` | Yes | Analyze food-label image. Body: `{image_base64, media_type?, idempotency_key?}` |
| GET | `/history/` | Yes | Paginated scan history (10/page) |
| GET | `/history/<pk>/` | Yes | Scan entry detail |
| DELETE | `/history/<pk>/` | Yes | Delete scan entry |

**Quota:** Free = 5/month, Pro = unlimited. Returns 429 when exceeded.

---

## Diary — `/api/diary/`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/` | Yes | DayLog for `?date=` (default: today) |
| POST | `/` | Yes | Add meal to day + return updated day log |
| GET | `/day/` | Yes | Alias of `GET /` |
| POST | `/entries/` | Yes | Create meal entry (returns entry only) |
| GET | `/entries/<pk>/` | Yes | Meal entry detail |
| PATCH | `/entries/<pk>/` | Yes | Update meal entry (partial) |
| DELETE | `/entries/<pk>/` | Yes | Delete meal entry |
| GET | `/week/` | Yes | Last 7 days summary |
| GET | `/health/` | Yes | DailyHealthLog for `?date=` |
| POST | `/health/` | Yes | Create/update health log |
| GET | `/health/week/` | Yes | Last 7 days health logs (+avg_glucose for diabetics) |

**meal_type values:** `breakfast`, `lunch`, `dinner`, `snack`

---

## Recipes — `/api/recipes/`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/` | Yes | Paginated recipes (12/page), filtered by user conditions |
| GET | `/recommend/` | Yes | Top recommendations. Query: `?restrictions=&macros=&difficulty=&meal_type=&limit=` |
| GET | `/<pk>/` | Yes | Recipe detail |
| POST | `/<pk>/favorite/` | Yes | Add to favorites (idempotent) |
| DELETE | `/<pk>/favorite/` | Yes | Remove from favorites |
| GET | `/shopping-list/` | Yes | Generated shopping list from favorites + diary |
| GET | `/shopping-list/items/` | Yes | Persisted shopping list items |
| POST | `/shopping-list/items/` | Yes | Create item (requires `idempotency_key`) |
| PATCH | `/shopping-list/items/<pk>/` | Yes | Update item (partial) |
| DELETE | `/shopping-list/items/<pk>/` | Yes | Delete item (idempotent) |

**Filter params for `GET /`:** `meal_type`, `min_protein`, `max_prep`, `difficulty`, `bajo_ig`, `favorites`, `local_only`

**Recommend restrictions:** `sin_tacc`, `sin_lactosa`, `sin_azucar`, `bajo_ig`
**Recommend macros:** `high_protein`, `low_carb`, `high_fiber`

---

## Insights — `/api/insights/`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/weekly/` | Yes | Weekly nutrition summary |
| GET | `/streak/` | Yes | Current and longest logging streak |
| GET | `/glycemic/` | Yes | Weekly glycemic load (**diabetics only** — 403 otherwise) |
| GET | `/water/` | Yes | Today's water log |
| PATCH | `/water/` | Yes | Update water log. Body: `{glasses}` (max 8) |
| GET | `/shopping-list/` | Yes | Shopping list from favorite recipes |

---

## Market — `/api/market/`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/` | Yes | Weekly market (auto-generates if missing) |
| POST | `/regenerate/` | Yes | Force regenerate. Body: `{force?: bool}` |
| GET | `/base/` | Yes | Base food catalog (filtered by user conditions) |
| POST | `/items/` | Yes | Add custom item. Body: `{name, quantity, unit?, ...}` |
| PUT | `/items/<pk>/` | Yes | Update item (full) |
| PATCH | `/items/<pk>/` | Yes | Update item (partial) |
| DELETE | `/items/<pk>/` | Yes | Delete item |

---

## Payments — `/api/payments/`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/checkout/stripe/` | Yes | Create Stripe Pro checkout. Body: `{plan: "pro"}` |
| POST | `/webhook/stripe/` | Public | Stripe webhook (signing-secret verified). Handles `checkout.session.completed` (activate Pro) and `invoice.paid` (renew to the billed period) |
| GET | `/subscription/` | Yes | Current plan + scan quota |

---

## Sync — `/api/sync/`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/batch/` | Yes | Drain offline queue (max 100 ops, idempotent, FIFO) |

**Body:**
```json
{
  "operations": [
    {"type": "scan|meal|favorite|shopping", "endpoint": "...", "payload": {...}, "idempotency_key": "uuid"}
  ]
}
```

**Response:**
```json
{
  "data": {
    "synced": [{"idempotency_key": "...", "type": "...", "entity_id": 1}],
    "failed": [{"idempotency_key": "...", "type": "...", "error": "..."}]
  }
}
```

---

## Schema

OpenAPI schema available to staff accounts only (`is_staff`), with a JWT or a
Django admin session. Anonymous requests get 401 and non-staff users 403:

- `GET /api/schema/`: raw YAML
- `GET /api/docs/`: Swagger UI
- `GET /api/redoc/`: ReDoc

Routes under `/internal/` are never included in the schema.

Swagger UI and ReDoc assets are served by the backend itself, so the API reference
works under the production Content Security Policy without third-party CDN access.

## Health

- `GET /api/health/`: public liveness probe, returns
  `{"data": {"status": "ok"}, "message": "OK"}`. No database access and no
  throttling, so deploy scripts and container healthchecks can poll it.
