/**
 * Level-1 primary destinations that show the bottom navigation bar.
 * Level-2 subviews (profile, history, detail screens, shopping list,
 * payment callbacks) and auth/onboarding screens hide the bottom nav
 * and rely on their top `StickyBar` back navigation instead.
 */
const NAV_VISIBLE_PATHS = new Set([
  "/scanner",
  "/diary",
  "/recipes",
  "/insights",
  "/market",
  "/upgrade",
]);

/** The bottom nav shows only on Level-1 signed-in tabs. */
export function shouldShowBottomNav(
  pathname: string,
  isAuthenticated: boolean,
): boolean {
  if (!isAuthenticated) return false;
  const normalized =
    pathname.length > 1 ? pathname.replace(/\/+$/, "") : pathname;
  return NAV_VISIBLE_PATHS.has(normalized);
}
