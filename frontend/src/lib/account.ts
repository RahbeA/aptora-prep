import { useEffect, useSyncExternalStore } from "react";
import { AceEngine, type AceAccessory, type AceColor } from "../components/ace/engine";
import { api } from "./api";
import { currentUser, updateUser, useAuth, type Prefs, type User } from "./auth";

export type Notice = { id: number; category: "reminder" | "achievement" | "account"; icon: string; title: string; body: string; href: string; at: string; date: string; unread: boolean };

export type SearchItem = { title: string; meta: string; to?: string; question?: number };
export type SearchGroup = { key: "lessons" | "skills" | "questions" | "flashcards"; label: string; items: SearchItem[] };

export const accountApi = {
  save: (data: { name?: string; grade?: string; email?: string; password?: string }) => api<{ user: User; verify: boolean }>("auth/account/", data),
  password: (current: string, next: string) => api("auth/password/change/", { current, new: next }),
  /** Accounts with a password confirm with it; Google-only accounts confirm by typing their email. */
  remove: (confirm: { password?: string; confirm?: string }) => api("auth/account/delete/", confirm),
  linkGoogle: (id_token: string) => api<{ user: User }>("auth/google/link/", { id_token }),
  exportUrl: "/api/auth/export/",
  notifications: () => api<{ items: Notice[]; unread: number }>("auth/notifications/"),
  read: (body: { ids?: number[]; all?: boolean }) => api<{ unread: number }>("auth/notifications/read/", body),
  count: () => api<{ unread: number }>("auth/notifications/count/"),
  search: (q: string) => api<{ q: string; groups: SearchGroup[] }>(`learning/search/?q=${encodeURIComponent(q)}`),
};

/** Save some settings. Updates the signed-in user right away so the page reacts before the server answers. */
export async function savePrefs(changes: Prefs) {
  const user = currentUser();
  if (user) updateUser({ ...user, prefs: { ...user.prefs, ...changes } });
  try {
    const r = await api<{ prefs: Prefs }>("auth/prefs/", changes);
    const now = currentUser();
    if (now) updateUser({ ...now, prefs: r.prefs });
  } catch (e) {
    if (user) updateUser(user);
    throw e;
  }
}

export const usePrefs = (): Prefs => useAuth().user?.prefs ?? {};

/** Applies display settings to the whole page and keeps Ace's look in step with the account. */
export function PrefsEffects() {
  const { user } = useAuth();
  const p = user?.prefs;
  useEffect(() => {
    const c = document.documentElement.classList;
    c.toggle("a11y-large", !!p?.large_text);
    c.toggle("reduce-motion", !!p?.reduce_motion);
    c.toggle("a11y-dyslexia", !!p?.dyslexia);
  }, [p?.large_text, p?.reduce_motion, p?.dyslexia]);
  useEffect(() => {
    if (!p || user?.role === "parent") return;
    const want = { color: (p.ace_color ?? "blue") as AceColor, accessory: (p.ace_accessory ?? "none") as AceAccessory };
    let have: { color?: string; accessory?: string } = {};
    try { have = JSON.parse(localStorage.getItem("aptora-ace") || "{}") || {}; } catch { /* storage unavailable */ }
    if (have.color !== want.color || have.accessory !== want.accessory) AceEngine.setSkin(want);
  }, [p, p?.ace_color, p?.ace_accessory, user?.role]);
  return null;
}

// ---- Unread count for parents (students get theirs in the study summary) ----
let unread = 0;
const subs = new Set<() => void>();
const setUnread = (n: number) => {
  unread = n;
  subs.forEach((l) => l());
};
export const publishUnread = setUnread;

export function useParentUnread(enabled: boolean) {
  const n = useSyncExternalStore((l) => (subs.add(l), () => subs.delete(l)), () => unread, () => 0);
  useEffect(() => {
    if (enabled) accountApi.count().then((r) => setUnread(r.unread)).catch(() => {});
  }, [enabled]);
  return n;
}

export const initialsOf = (name: string, email: string) =>
  (name.trim().split(/\s+/).map((w) => w[0]).join("").slice(0, 2) || email[0] || "?").toUpperCase();
