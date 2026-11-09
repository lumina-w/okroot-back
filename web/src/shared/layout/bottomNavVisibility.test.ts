import { describe, expect, it } from "vitest";
import { shouldShowBottomNav } from "./bottomNavVisibility";

describe("shouldShowBottomNav", () => {
  it.each([
    "/scanner",
    "/scanner/history",
    "/scanner/history/42",
    "/diary",
    "/recipes",
    "/recipes/7",
    "/recipes/shopping-list",
    "/shopping-list",
    "/shopping-list/upload",
    "/insights",
    "/market",
    "/upgrade",
    "/payments/success",
    "/payments/error",
    "/terms",
    "/privacy",
    "/unknown-route",
  ])("shows the nav on %s when signed in", (path) => {
    expect(shouldShowBottomNav(path, true)).toBe(true);
  });

  it.each([
    "/",
    "/profile",
    "/profile/",
    "/login",
    "/register",
    "/reset-password",
    "/confirm-email",
    "/onboarding",
  ])("hides the nav on %s", (path) => {
    expect(shouldShowBottomNav(path, true)).toBe(false);
  });

  it("hides the nav when signed out", () => {
    expect(shouldShowBottomNav("/terms", false)).toBe(false);
    expect(shouldShowBottomNav("/scanner", false)).toBe(false);
  });
});
