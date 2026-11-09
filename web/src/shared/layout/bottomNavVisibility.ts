/**
 * Screens that never show the bottom nav: the profile screen and the
 * auth / onboarding flow (the user is signed out or mid-setup there).
 */
const NAV_HIDDEN_PATHS = new Set([
  "/",
  "/login",
  "/register",
  "/reset-password",
  "/confirm-email",
  "/onboarding",
  "/profile",
]);

/** The bottom nav shows on every signed-in screen except the hidden ones. */
export function shouldShowBottomNav(
  pathname: string,
  isAuthenticated: boolean,
): boolean {
  if (!isAuthenticated) return false;
  const normalized =
    pathname.length > 1 ? pathname.replace(/\/+$/, "") : pathname;
  return !NAV_HIDDEN_PATHS.has(normalized);
}
