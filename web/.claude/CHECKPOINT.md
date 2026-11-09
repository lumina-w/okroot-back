# Checkpoint

## Current state
- Branch `feat/bottom-nav-everywhere`, based on `dev` at 8b809bb (design system v2 migration, #57).
- UI runs on OKroot design system v2.0 (`docs/DESIGN-SYSTEM.md`).
- Four gates green locally: typecheck, lint, test (54 files, 304 tests), build.

## What this change did (issue #60)
- The bottom nav now renders from the app shell (`src/shared/layout/PhoneFrame.tsx`) instead of `MainLayout`,
  so it stays visible on every signed-in screen, including detail screens (scan detail, recipe detail,
  shopping list, Mi lista, CSV upload), Terms, Privacy and 404.
- Hidden on `/profile` (as the issue asks) and on the auth / onboarding flow (`/`, `/login`, `/register`,
  `/reset-password`, `/confirm-email`, `/onboarding`), and whenever the user is signed out.
- Visibility rule lives in `src/shared/layout/bottomNavVisibility.ts` with unit tests.
- Screens that newly show the nav got `pb-[120px]` so content is not hidden behind it.
- `docs/DESIGN-SYSTEM.md` updated (§8 Bottom nav, §9 screen patterns, §13 history).

## Pending
- Visual check on a real device/browser of the newly covered screens (not run by the agent).
- Confirm with product that hiding the nav on onboarding and auth screens is intended
  (the issue only names profile as the exception).
