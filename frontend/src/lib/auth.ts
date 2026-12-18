import { useEffect, useSyncExternalStore } from "react";
import { api } from "./api";

export type Role = "student" | "parent";
export type Grade = "8th" | "9th" | "10th" | "11th" | "12th";
export type Prefs = {
  hints?: boolean; timer?: boolean; explain?: boolean; sound?: boolean; study_time?: "after_school" | "evening" | "morning";
  n_reminder?: boolean; n_streak?: boolean; n_weekly?: boolean; n_challenges?: boolean; n_monthly?: boolean; n_streak_broken?: boolean; n_test_done?: boolean;
  large_text?: boolean; reduce_motion?: boolean; dyslexia?: boolean; extended_time?: boolean;
  ace_color?: string; ace_accessory?: string;
};
export type User = { first_name: string; name: string; email: string; role: Role | null; grade: string; email_verified: boolean; joined: string; prefs: Prefs;
  /** False for accounts made with Google that haven't set a password. */ has_password: boolean; google: boolean;
  /** Made before the age gate: asked once after login for birth month/year and terms. */ needs_details?: boolean;
  /** Has Pro. Today only through Founding 100 (first 100 waitlist signups, matched by verified email). */ pro?: boolean;
  founding_100?: boolean };
/** Birth month (1-12) and year, asked at signup. Anyone who may be under 13 is turned away. */
export type Birth = { birth_month: number | null; birth_year: number | null };

type State = { status: "loading" | "ready"; user: User | null };

// One shared copy of "who is logged in", so every component sees the same thing.
let state: State = { status: "loading", user: null };
const listeners = new Set<() => void>();
const set = (next: State) => {
  state = next;
  listeners.forEach((l) => l());
};
const setUser = (user: User | null) => {
  const changed = state.user?.email !== user?.email;
  set({ status: "ready", user });
  // Lets per-user caches (like the study summary) reset when someone logs in or out.
  if (changed && typeof window !== "undefined") window.dispatchEvent(new Event("aptora:session"));
};

let loading: Promise<void> | null = null;
export function loadSession(force = false) {
  if (!loading || force) {
    loading = api<{ user: User | null }>("auth/me/")
      .then((r) => setUser(r.user))
      .catch(() => setUser(null));
  }
  return loading;
}

const SERVER: State = { status: "loading", user: null };

/** Current session. Fetches /api/auth/me/ once per page load. */
export function useAuth() {
  const s = useSyncExternalStore(
    (l) => {
      listeners.add(l);
      return () => listeners.delete(l);
    },
    () => state,
    () => SERVER,
  );
  useEffect(() => void loadSession(), []);
  return s;
}

/** Replace the signed-in user after an account change (name, email, settings). */
export const updateUser = (user: User | null) => setUser(user);
export const currentUser = () => state.user;

export const auth = {
  async signup(data: { role: Role; first_name: string; email: string; password: string; grade: Grade | ""; agree: boolean } & Birth) {
    const r = await api<{ user: User }>("auth/signup/", data);
    setUser(r.user);
    return r.user;
  },
  async login(data: { email: string; password: string; remember: boolean }) {
    const r = await api<{ user: User }>("auth/login/", data);
    setUser(r.user);
    return r.user;
  },
  /** Signs in with a verified Google token. A brand-new email first comes back as needs_profile. */
  async google(data: { id_token: string; role?: Role; first_name?: string; grade?: Grade | ""; agree?: boolean } & Partial<Birth>) {
    const r = await api<{ user: User; created: boolean } | { needs_profile: true; email: string; first_name: string }>("auth/google/", data);
    if ("user" in r) setUser(r.user);
    return r;
  },
  /** For accounts made before the age gate. */
  async details(data: Birth & { agree: boolean }) {
    const r = await api<{ user: User }>("auth/details/", data);
    setUser(r.user);
    return r.user;
  },
  unlinkGoogle: async () => {
    const r = await api<{ user: User }>("auth/google/unlink/", {});
    setUser(r.user);
    return r.user;
  },
  async logout() {
    await api("auth/logout/", {});
    setUser(null);
  },
  async verify(code: string) {
    const r = await api<{ user: User }>("auth/verify/", { code });
    setUser(r.user);
    return r.user;
  },
  resend: () => api("auth/verify/resend/", {}),
  forgot: (email: string) => api("auth/password/forgot/", { email }),
  resetCheck: (uid: string, token: string) => api<{ email: string }>("auth/password/reset/check/", { uid, token }),
  reset: (uid: string, token: string, password: string) => api("auth/password/reset/", { uid, token, password }),
};
