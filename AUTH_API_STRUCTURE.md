# Auth API Structure — `root-api.wavival.dev`

Generated from `GET /api/schema/` (drf-spectacular, OpenAPI 3.0.3) on 2026-05-19.

Auth scheme advertised by schema: **`jwtAuth`** — `Authorization: Bearer <access_token>`.

> Note on `security` in the schema: `Register`, `Login`, and `Refresh` are public in code, but drf-spectacular emits `security: [{jwtAuth: []}, {}]` (= "auth optional"). Treat them as **no-auth** from the client.

---

## 1. Endpoint Matrix

| Endpoint | Method | Auth | Request Body | Success | Error |
| --- | --- | --- | --- | --- | --- |
| `/api/auth/register/` | POST | — | `Register` `{email, name, password}` | `201 TokenResponse` `{access, refresh, user}` | `400 ErrorResponse` `{error, detail}` |
| `/api/auth/login/` | POST | — | `Login` `{email, password}` | `200 TokenResponse` `{access, refresh, user}` | `400` / `401 ErrorResponse` `{error, detail}` |
| `/api/auth/refresh/` | POST | — | `TokenRefresh` `{refresh}` | `200 TokenRefresh` `{access, refresh}` (rotates) | `401 {detail, code}` (SimpleJWT) |
| `/api/auth/logout/` | POST | Bearer | `Logout` `{refresh}` | `200 EmptyDataResponse` `{data: null, message}` | `400 ErrorResponse` `{error, detail}` |
| `/api/auth/me/` | GET | Bearer | — | `200 UserProfileResponse` `{data: UserProfile, message}` | `401 {detail}` (DRF default) |
| `/api/auth/onboarding/` | POST | Bearer | `Onboarding` (see §3) | `200 UserProfileResponse` `{data: UserProfile, message}` | `400` / `401 ErrorResponse` |
| `/api/auth/profile/` | PATCH | Bearer | `PatchedProfileUpdate` (partial) | `200 UserProfileResponse` | `400` / `401 ErrorResponse` |
| `/api/auth/triggers/` | GET | Bearer | — | `200` list of `UserTrigger` | `401` |
| `/api/auth/triggers/` | POST | Bearer | `UserTrigger` `{ingredient_name, condition, confirmed?, notes?}` | `201` | `400` / `401` |
| `/api/auth/triggers/{id}/` | DELETE | Bearer | — | `204 No Content` | `401` / `404` |

> ⚠️ Error envelope is **NOT uniform**. Custom views (`Register`, `Login`, `Logout`, `Onboarding`, `Profile`, etc.) return `ErrorResponse` = `{"error": str, "detail": any}`. SimpleJWT / DRF defaults (`/me/` 401, `/refresh/` 401) return `{"detail": str, "code"?: str, "messages"?: [...]}`. Client must accept both.

---

## 2. Component Schemas (auth-relevant)

### `Register` — request body for POST `/api/auth/register/`

```json
{
  "email":    "string<email>, max 254",
  "name":     "string, max 150",
  "password": "string, min 8 (writeOnly)"
}
```
**Required:** `email`, `name`, `password`.
> Body does NOT accept `age`, `sex`, `weight`, `height`, `activity_level`, `dietary_restrictions`. Those go to `/api/auth/onboarding/`.

### `Login`

```json
{ "email": "string<email>", "password": "string" }
```

### `TokenResponse` — 200/201 for register & login

```json
{
  "access":  "<JWT>",
  "refresh": "<JWT>",
  "user":    UserProfile
}
```

### `TokenRefresh` — request & response for POST `/api/auth/refresh/`

Request: `{ "refresh": "<JWT>" }`
Response (`200`): `{ "access": "<new JWT>", "refresh": "<new JWT>" }`
> Refresh **rotates**: the old refresh is blacklisted after one use. Reuse yields `401 {"detail":"Token is blacklisted","code":"token_not_valid"}`.

### `Logout`

Request: `{ "refresh": "<JWT>" }`
Response (`200`, `EmptyDataResponse`): `{ "data": null, "message": "Logged out successfully." }`

### `Onboarding`

```json
{
  "weight_kg":      "number<double>, min 1",
  "height_cm":      "number<double>, min 1",
  "age":            "integer, min 1",
  "activity_level": "sedentary|light|moderate|active|very_active",
  "fit_goal":       "none|reduce_fat|build_muscle|maintain",
  "is_celiaca":     "boolean, default false",
  "is_diabetica":   "boolean, default false",
  "is_lactosa":     "boolean, default false"
}
```
**Required:** `weight_kg`, `height_cm`, `age`, `activity_level`, `fit_goal`.
> No `sex` field — TDEE formula in `apps/users/utils.py` does not take sex as input.

### `PatchedProfileUpdate` (PATCH `/api/auth/profile/`, all optional)

```
name, weight_kg, height_cm, age,
activity_level (enum), fit_goal (enum),
is_celiaca, is_diabetica, is_lactosa,
prefer_local_ingredients
```

### `UserProfile` (returned by `/me/`, login, register, onboarding, profile)

| Field | Type | Notes |
| --- | --- | --- |
| `id` | integer | readOnly |
| `email` | string<email> | maxLength 254 |
| `name` | string | maxLength 150 |
| `is_celiaca` | boolean | |
| `is_diabetica` | boolean | |
| `is_lactosa` | boolean | |
| `fit_goal` | `FitGoalEnum` | `none\|reduce_fat\|build_muscle\|maintain` |
| `weight_kg` | number\|null | |
| `height_cm` | number\|null | |
| `age` | integer\|null | |
| `activity_level` | `ActivityLevelEnum` | `sedentary\|light\|moderate\|active\|very_active` |
| `tdee_kcal` | integer\|null | readOnly (server-calculated) |
| `daily_calorie_target` | integer\|null | readOnly |
| `is_pro` | boolean | readOnly |
| `prefer_local_ingredients` | boolean | |
| `onboarding_complete` | boolean | |
| `date_joined` | string<date-time> | readOnly |

**Required (always present):** `id`, `email`, `name`, `is_pro`, `tdee_kcal`, `daily_calorie_target`, `date_joined`.

### `ErrorResponse` (custom views)

```json
{ "error": "string", "detail": <any> }
```
`detail` is either a string (e.g. `"Email or password is incorrect."`) or a dict of field → list (e.g. `{"email":["user with this email already exists."]}`).

### `EmptyDataResponse`

```json
{ "data": null, "message": "string" }
```

### Enums

| Enum | Values |
| --- | --- |
| `ActivityLevelEnum` / `OnboardingActivityLevelEnum` | `sedentary`, `light`, `moderate`, `active`, `very_active` |
| `FitGoalEnum` / `OnboardingFitGoalEnum` | `none`, `reduce_fat`, `build_muscle`, `maintain` |

---

## 3. Endpoint Detail

### POST `/api/auth/register/`

- **Auth:** none.
- **Headers:** `Content-Type: application/json`.
- **Body:** `Register`.
- **Success 201:** `TokenResponse`.
- **Error 400:** `ErrorResponse`. E.g. missing field → `{"error":"Registration failed","detail":{"name":["This field is required."]}}`. Duplicate email → `{"error":"Registration failed","detail":{"email":["user with this email already exists."]}}`.

```bash
curl -X POST https://root-api.wavival.dev/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email":"u@example.com","name":"Test","password":"TestPass123!"}'
```
```json
{
  "access": "eyJhbGciOiJIUzI1NiIs...",
  "refresh": "eyJhbGciOiJIUzI1NiIs...",
  "user": { "id": 2, "email": "u@example.com", "name": "Test", "is_celiaca": false, "is_diabetica": false, "is_lactosa": false, "fit_goal": "none", "weight_kg": null, "height_cm": null, "age": null, "activity_level": "sedentary", "tdee_kcal": null, "daily_calorie_target": null, "is_pro": false, "prefer_local_ingredients": false, "onboarding_complete": false, "date_joined": "2026-05-19T18:22:47.043283Z" }
}
```

### POST `/api/auth/login/`

- **Auth:** none.
- **Body:** `Login`.
- **Success 200:** `TokenResponse`.
- **Error 400:** validation. **Error 401:** `{"error":"Invalid credentials","detail":"Email or password is incorrect."}` (same response for unknown email and wrong password — no user enumeration).

```bash
curl -X POST https://root-api.wavival.dev/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"u@example.com","password":"TestPass123!"}'
```

### POST `/api/auth/refresh/`

- **Auth:** none (refresh token itself in body).
- **Body:** `{"refresh": "<JWT>"}`.
- **Success 200:** `{"access": "<new>", "refresh": "<new>"}`. **The refresh is rotated** — store the new one and discard the old.
- **Error 401:** `{"detail":"Token is blacklisted","code":"token_not_valid"}` if refresh already used or revoked.

```bash
curl -X POST https://root-api.wavival.dev/api/auth/refresh/ \
  -H "Content-Type: application/json" \
  -d '{"refresh":"<refresh JWT>"}'
```

### POST `/api/auth/logout/`

- **Auth:** `Authorization: Bearer <access>`.
- **Body:** `{"refresh": "<JWT>"}`.
- **Success 200:** `{"data": null, "message": "Logged out successfully."}` (refresh now blacklisted).
- **Error 400:** missing refresh or invalid token.

```bash
curl -X POST https://root-api.wavival.dev/api/auth/logout/ \
  -H "Authorization: Bearer <access>" \
  -H "Content-Type: application/json" \
  -d '{"refresh":"<refresh JWT>"}'
```

### GET `/api/auth/me/`

- **Auth:** `Authorization: Bearer <access>`.
- **Success 200:** `{"data": UserProfile, "message": "User profile retrieved."}`.
- **Error 401 (missing token):** `{"detail":"Authentication credentials were not provided."}`.
- **Error 401 (invalid/expired token):** `{"detail":"Given token not valid for any token type","code":"token_not_valid","messages":[{"token_class":"AccessToken","token_type":"access","message":"Token is invalid or expired"}]}`.

```bash
curl https://root-api.wavival.dev/api/auth/me/ \
  -H "Authorization: Bearer <access>"
```

### POST `/api/auth/onboarding/`

- **Auth:** `Authorization: Bearer <access>`.
- **Body:** `Onboarding`.
- **Success 200:** `UserProfileResponse` with `tdee_kcal`, `daily_calorie_target`, and `onboarding_complete: true` populated.
- **Error 400:** validation. **401:** missing/invalid token.

```bash
curl -X POST https://root-api.wavival.dev/api/auth/onboarding/ \
  -H "Authorization: Bearer <access>" \
  -H "Content-Type: application/json" \
  -d '{
    "weight_kg": 65,
    "height_cm": 165,
    "age": 30,
    "activity_level": "moderate",
    "fit_goal": "maintain",
    "is_celiaca": true,
    "is_diabetica": false,
    "is_lactosa": false
  }'
```

### PATCH `/api/auth/profile/`

- **Auth:** Bearer.
- **Body:** `PatchedProfileUpdate` (any subset). Server recalculates TDEE if any of `weight_kg, height_cm, age, activity_level, fit_goal` change.
- **Success 200:** `UserProfileResponse`.

```bash
curl -X PATCH https://root-api.wavival.dev/api/auth/profile/ \
  -H "Authorization: Bearer <access>" \
  -H "Content-Type: application/json" \
  -d '{"weight_kg": 62}'
```

---

## 4. JWT Notes (observed, not in schema)

| Property | Value |
| --- | --- |
| Algorithm | `HS256` |
| Header | `{"alg":"HS256","typ":"JWT"}` |
| Claims | `token_type`, `exp`, `iat`, `jti`, `user_id` |
| User ID claim | **`user_id`** (not `sub`) |
| Access TTL | **3600 s = 60 min** |
| Refresh TTL | **604800 s = 7 days** |
| Rotation | Yes — `ROTATE_REFRESH_TOKENS=True` |
| Blacklist on rotation | Yes — `BLACKLIST_AFTER_ROTATION=True` |

Decode payload client-side (do NOT verify signature without the secret):

```ts
function decodeJwt<T>(tok: string): T {
  const [, payload] = tok.split(".");
  return JSON.parse(atob(payload.replace(/-/g, "+").replace(/_/g, "/")));
}
type AccessPayload = { token_type: "access"; exp: number; iat: number; jti: string; user_id: number };
```

---

## 5. Related response schemas (used elsewhere, for context)

`DayLog`, `WeekDay`, `WeekSummary`, `MealEntry`, `Recipe`, `RecipeFavorite`, `ScanEntry`, `BatchSyncRequest`. See `/api/schema/swagger/` or `GET /api/schema/`.
