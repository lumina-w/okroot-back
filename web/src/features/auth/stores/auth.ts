import { create } from "zustand";
import type { Condition, OnboardingData } from "@/shared/types";
import type {
  AuthResponse,
  PersistedAuth,
  User,
} from "@/features/auth/types/auth";

const CONDITION_LABELS: Record<Condition, string> = {
  celiaca: "Celíaca",
  diabetica: "Diabética T2",
  lactosa: "Sin lactosa",
};

const STORAGE_KEY: string =
  import.meta.env.VITE_AUTH_STORAGE_KEY || "root.auth";

export type AuthStatus =
  | "idle"
  | "loading"
  | "authenticated"
  | "unauthenticated";

interface AuthState {
  user: User | null;
  access: string | null;
  refresh: string | null;
  status: AuthStatus;
}

interface AuthActions {
  /** Persist a fresh login/register response. */
  setSession: (res: AuthResponse) => void;
  /** Replace only the access token (after refresh). */
  setAccessToken: (token: string) => void;
  /** Replace both tokens (after refresh when backend rotates the refresh token). */
  setTokens: (access: string, refresh: string) => void;
  /** Replace the in-memory user (e.g. after /auth/me). */
  setUser: (user: User) => void;
  /** Wipe all auth state + storage. */
  clearAuth: () => void;
  /** Alias of clearAuth, preserved for existing callers. */
  signOut: () => void;
  /** Hydrate from localStorage on app boot. */
  hydrate: () => void;
  /** Merge onboarding fields into the current user. */
  setUserFromOnboarding: (data: OnboardingData) => void;
  /** Local-only patch of the current user (NOT persisted to backend). */
  updateUser: (patch: Partial<Omit<User, "id" | "email">>) => void;
}

type Store = AuthState & AuthActions;

function readPersisted(): PersistedAuth | null {
  if (typeof localStorage === "undefined") return null;
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return null;
  try {
    const parsed = JSON.parse(raw) as PersistedAuth;
    if (!parsed.access || !parsed.refresh || !parsed.user) return null;
    return parsed;
  } catch {
    return null;
  }
}

function writePersisted(data: PersistedAuth | null): void {
  if (typeof localStorage === "undefined") return;
  if (data === null) {
    localStorage.removeItem(STORAGE_KEY);
    return;
  }
  localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
}

const initial: AuthState = {
  user: null,
  access: null,
  refresh: null,
  status: "unauthenticated",
};

export const useAuthStore = create<Store>((set, get) => ({
  ...initial,

  setSession: (res) => {
    writePersisted({
      access: res.access,
      refresh: res.refresh,
      user: res.user,
    });
    set({
      access: res.access,
      refresh: res.refresh,
      user: res.user,
      status: "authenticated",
    });
  },

  setAccessToken: (token) => {
    const { refresh, user } = get();
    if (refresh && user) {
      writePersisted({ access: token, refresh, user });
    }
    set({ access: token });
  },

  setTokens: (access, refresh) => {
    const { user } = get();
    if (user) {
      writePersisted({ access, refresh, user });
    }
    set({ access, refresh });
  },

  setUser: (user) => {
    const { access, refresh } = get();
    if (access && refresh) {
      writePersisted({ access, refresh, user });
    }
    set({ user, status: "authenticated" });
  },

  clearAuth: () => {
    writePersisted(null);
    set({ ...initial });
  },

  signOut: () => {
    writePersisted(null);
    set({ ...initial });
  },

  hydrate: () => {
    const persisted = readPersisted();
    if (persisted) {
      set({
        access: persisted.access,
        refresh: persisted.refresh,
        user: persisted.user,
        status: "authenticated",
      });
    }
  },

  setUserFromOnboarding: (data) => {
    const current = get().user;
    if (!current) return;
    const next: User = {
      ...current,
      conditions: data.conditions.map((c) => CONDITION_LABELS[c]),
      dietary_restrictions: data.conditions,
      age: data.age,
      weight: data.weight,
      height: data.height,
      activityLevel: data.activityLevel,
      goal: data.goal,
    };
    const { access, refresh } = get();
    if (access && refresh) {
      writePersisted({ access, refresh, user: next });
    }
    set({ user: next });
  },

  updateUser: (patch) => {
    const current = get().user;
    if (!current) return;
    const next: User = { ...current, ...patch };
    const { access, refresh } = get();
    if (access && refresh) {
      writePersisted({ access, refresh, user: next });
    }
    set({ user: next });
  },
}));

/* Eager hydration on module load (browser only) */
if (typeof window !== "undefined") {
  useAuthStore.getState().hydrate();
}
