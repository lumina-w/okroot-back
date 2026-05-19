# Frontend Checklist vs Backend Schema

Source of truth: `AUTH_API_STRUCTURE.md` (extracted from `/api/schema/` on 2026-05-19).

## Sign-up flow

- [ ] `RegisterPage` POSTs **only** `{email, name, password}` to `/api/auth/register/`. No `age`, `sex`, `weight`, `height`, `activity_level`, `dietary_restrictions` in this call.
- [ ] After register success, store `access` + `refresh` and navigate to `OnboardingPage`.
- [ ] `OnboardingPage` POSTs to `/api/auth/onboarding/` (requires `Authorization: Bearer <access>`) with `{weight_kg, height_cm, age, activity_level, fit_goal, is_celiaca, is_diabetica, is_lactosa}`.
- [ ] Map UI fields → backend enums:
  - Activity: `sedentary | light | moderate | active | very_active`.
  - Goal: `none | reduce_fat | build_muscle | maintain`.
- [ ] Restrictions are **three booleans** (`is_celiaca`, `is_diabetica`, `is_lactosa`), NOT an array of strings like `["celiac"]`.
- [ ] `sex` field does not exist server-side. Either drop it from the UI or store locally only.
- [ ] On onboarding success, set `onboardingComplete=true` from response `data.onboarding_complete`.

## Login flow

- [ ] `LoginPage` POSTs `{email, password}` to `/api/auth/login/`.
- [ ] Stores `access`, `refresh`, `user` from `TokenResponse`.
- [ ] If `user.onboarding_complete === false` → route to onboarding, not home.

## Auth state

- [ ] Tokens live in **Zustand store** (or memory). NOT in `localStorage` (XSS risk). If persistence is required across reloads, use `sessionStorage` or an `HttpOnly` cookie set by a thin BFF.
- [ ] `useAuth()` selector exposes `{accessToken, refreshToken, user, isAuthenticated}`.
- [ ] Logout clears the Zustand store AND POSTs `/api/auth/logout/` with `{refresh}` (server blacklists).

## API client (`fetch` / `axios`)

- [ ] Default `Authorization: Bearer <access>` header for every call **except** `/api/auth/{register,login,refresh}/`.
- [ ] `Content-Type: application/json` on every POST/PATCH.
- [ ] Base URL from env var: `VITE_API_URL=https://root-api.wavival.dev`.

## Refresh logic

- [ ] `POST /api/auth/refresh/` with body `{refresh}`. **No Authorization header.**
- [ ] Response is `{access, refresh}` — **must overwrite stored refresh** with the new one (rotation). Old refresh becomes blacklisted on the server.
- [ ] Schedule refresh ~5 min before access `exp`. Access TTL is **60 min**, so refresh at minute 55, NOT minute 4.
- [ ] On `401 token_not_valid` from any call: attempt one refresh, retry the original request once, otherwise hard-logout.
- [ ] Concurrent 401s: queue parallel requests during refresh; resolve all with the new token (single in-flight refresh).
- [ ] If refresh returns `401 Token is blacklisted` or `token_not_valid`: clear store + redirect to login.

## JWT decoding (client-side, signature NOT verified)

- [ ] `decodeJwt(token)` reads `payload.user_id` (NOT `sub`).
- [ ] Read `payload.exp` for refresh scheduling. Treat `exp` as **seconds**, not ms (`Date.now()/1000`).
- [ ] Refresh TTL is **7 days** (not 14) — long-idle sessions log out after a week.

## Error handling

- [ ] Error handler accepts BOTH envelopes:
  - Custom views: `{error: string, detail: string | Record<string, string[]>}`.
  - SimpleJWT/DRF defaults: `{detail: string, code?: string, messages?: any[]}`.
- [ ] Helper `extractError(resp)` returns a single user-facing string. For dict `detail`, flatten field errors (e.g. `"email: user with this email already exists."`).
- [ ] On `401` from `/me/` or any authenticated call → trigger refresh flow.
- [ ] On `400` from register with `detail.email[0]` containing "already exists" → show "email is taken" UI.

## CORS / environment

- [ ] App origin (e.g. `https://app.wavival.dev`, `http://localhost:5173`) must be in `CORS_ALLOWED_ORIGINS` on Railway. Currently **not configured** — coordinate before testing in browser. See `BACKEND_VERIFICATION.md` §4.
- [ ] `credentials: "include"` is NOT needed (tokens go via `Authorization` header).

## Response shape normalization

- [ ] `login`/`register` return user **flat** as `user: {...}`. `/me/` and `/onboarding/` return it wrapped as `{data: {...}, message}`. Normalize to a single `User` type in the API client.
- [ ] Define a TS type from `UserProfile` (see `AUTH_API_STRUCTURE.md` §2). Read-only fields (`id`, `tdee_kcal`, `daily_calorie_target`, `is_pro`, `date_joined`) should be excluded from update payloads.

## Profile updates

- [ ] `EditProfilePage` uses `PATCH /api/auth/profile/`, sending only changed fields.
- [ ] If user edits `weight_kg`, `height_cm`, `age`, `activity_level`, or `fit_goal`, expect new `tdee_kcal` + `daily_calorie_target` in the response — update store.

## Triggers (allergy/intolerance ingredients)

- [ ] `GET /api/auth/triggers/` returns `{data: UserTrigger[], message}`.
- [ ] `POST /api/auth/triggers/` requires `{ingredient_name, condition}`. Uniqueness is `(user, ingredient_name, condition)` — duplicate yields `400 "Ya tenés un trigger para este ingrediente y condición."`.
- [ ] `DELETE /api/auth/triggers/{id}/` returns `204`.

## Smoke test before merging

- [ ] Register → land on onboarding.
- [ ] Submit onboarding → land on home.
- [ ] Reload page → still authenticated, `/me/` returns user.
- [ ] Wait 60+ min OR force-expire access → next call triggers refresh transparently.
- [ ] Logout → next call returns 401 and refresh fails with blacklist.
- [ ] Network panel: only `Authorization: Bearer …` and `Content-Type: application/json` headers sent.
