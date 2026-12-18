import { api } from "./api";

export type ShareKey = "time" | "progress" | "tests" | "goals" | "attention";
export type Share = Record<ShareKey, boolean>;
export const SHARE_LABELS: Record<ShareKey, string> = {
  time: "Study time and streaks",
  progress: "Course and skill progress",
  tests: "Practice test results",
  goals: "Goals and milestones",
  attention: "Areas needing attention",
};
export const DEFAULT_SHARE: Share = { time: true, progress: true, tests: true, goals: true, attention: false };

// ---- Student side ----
export type ParentRow = { id: number; parent: string; parent_email: string; initials: string; share: Share; since: string | null; sent: string; expires: string };
export type MyParents = { links: ParentRow[]; invites: ParentRow[] };
/** Who a parent code or invite link belongs to, before the student accepts. */
export type JoinPreview = { parent: { name: string; initials: string } };
export type JoinWith = { code: string } | { token: string };

// ---- Parent code and invite link ----
export type ParentCode = { code: string; token: string; days: number };
/** The invite link a parent shares. It opens the student's settings, which ask them to accept. The token
 * rides in the URL fragment, which browsers never send to a server or in a Referer header. */
export const inviteUrl = (token: string, origin = typeof window === "undefined" ? "" : window.location.origin) =>
  `${origin}/app/settings#parent=${encodeURIComponent(token)}`;
/** 6 characters with a dash in the middle for reading aloud: "K7P-4QX". */
export const showCode = (code: string) => (code.length === 6 ? `${code.slice(0, 3)}-${code.slice(3)}` : code);

const LINK_KEY = "aptora_parent_link";
/** Moves an invite token out of the fragment (#parent=<token>) into this tab's sessionStorage, so it
 * survives the sign-in or onboarding redirect and doesn't stay in the address bar. Safe to call often. */
export function stashInviteToken() {
  if (typeof window === "undefined") return;
  const m = /^#parent=([^&#]+)$/.exec(window.location.hash);
  if (!m) return;
  try {
    sessionStorage.setItem(LINK_KEY, decodeURIComponent(m[1]));
  } catch {
    return; // storage blocked: leave the fragment for the settings page to read
  }
  window.history.replaceState(window.history.state, "", `${window.location.pathname}${window.location.search}#parent`);
}
/** The stashed invite token (or one still in the fragment), removed so it's used once. */
export function takeInviteToken(): string | null {
  if (typeof window === "undefined") return null;
  stashInviteToken();
  try {
    const t = sessionStorage.getItem(LINK_KEY);
    sessionStorage.removeItem(LINK_KEY);
    if (t) return t;
  } catch {
    /* fall through */
  }
  const m = /^#parent=([^&#]+)$/.exec(window.location.hash);
  return m ? decodeURIComponent(m[1]) : null;
}

// ---- Parent side ----
export type StudentCard = { id: number; name: string; full_name: string; initials: string; grade: string };
export type Shared = { on: string[]; off: string[] };
export type Link = {
  id: number; status: "pending" | "expired" | "active" | "declined"; name: string; email: string; created: string; sent: string; expires: string;
  responded: string | null; share: Share; student: StudentCard | null; shared?: Shared; asked?: string | null;
};

export type Overview = {
  student: StudentCard; share: Share; shared: Shared; week: { label: string; start: string }; headline: string;
  status?: { tone: "good" | "warn" | "new"; text: string };
  time?: { seconds: number; label: string; goal_minutes: number; goal_label: string; studied: number; elapsed: number; streak: number; daily_minutes: number;
    days: { l: string; date: string; minutes: number | null; today: boolean; planned: boolean }[] };
  score?: null | { exam_label: string; exam?: string; scale: [number, number]; count: number; goal: number | null;
    first: { low: number; high: number; mid: number; score?: number | null; date: string }; latest: { low: number; high: number; mid: number; score?: number | null; date: string } };
  test?: { exam_label: string; date: string | null; days: number | null; label?: string; target: number | null };
  attention?: { name: string; course: string; pct: number }[];
  wins?: { icon: string; text: string }[];
  tips: { icon: string; title: string; text: string }[];
};

export type Detail = {
  student: StudentCard; share: Share; shared: Shared; meta: string;
  stats: { label: string; value: string }[];
  history?: { weeks: { start: string; label: string; minutes: number; current: boolean }[]; goal_minutes: number };
  tests?: { name: string; date: string; range: string; change: number | null }[];
  strengths?: { name: string; pct: number }[];
  areas?: { name: string; pct: number }[];
  goals?: { steps: { title: string; done: boolean; date?: string | null; progress?: string; next?: boolean }[];
    test: { title: string; date: string; days: number } | null; weekly: { goal_label: string; pct: number } };
  activity?: { when: string; icon: string; text: string }[];
};

export type Report = {
  kind: "weekly" | "monthly"; list: { key: string; title: string; sub: string }[]; shared: Shared;
  report: null | {
    key: string; title: string; range: string; in_progress: boolean; summary: string; improve: string | null;
    stats: { k: string; v: string; d: { text: string; tone: "up" | "down" | "neutral" } | null }[];
    subjects: { n: string; v: number }[];
    days: { l: string; minutes: number; level: number | null }[] | null;
  };
};

export const familyApi = {
  // parent
  links: () => api<{ links: Link[] }>("family/students/"),
  invite: (name: string, email: string) => api<{ link: Link }>("family/invites/", { name, email }),
  invite_status: (id: number) => api<{ link: Link }>(`family/invites/${id}/`),
  resend: (id: number) => api<{ link: Link }>(`family/invites/${id}/resend/`, {}),
  cancel: (id: number) => api<{ link: Link }>(`family/invites/${id}/cancel/`, {}),
  overview: (id: number) => api<Overview>(`family/students/${id}/overview/`),
  detail: (id: number) => api<Detail>(`family/students/${id}/detail/`),
  report: (id: number, kind: string, key?: string) => api<Report>(`family/students/${id}/reports/?kind=${kind}${key ? `&key=${key}` : ""}`),
  ask: (id: number) => api<{ link: Link }>(`family/students/${id}/ask/`, {}),
  remove: (id: number) => api(`family/students/${id}/remove/`, {}),
  code: () => api<ParentCode>("family/code/"),
  newCode: () => api<ParentCode>("family/code/", {}),
  // student
  mine: () => api<MyParents>("family/parents/"),
  preview: (w: JoinWith) => api<JoinPreview>("family/join/", w),
  join: (w: JoinWith, share: Share) => api<MyParents>("family/join/", { ...w, share, accept: true }),
  act: (id: number, action: "accept" | "decline" | "share" | "disconnect", share?: Share) => api<MyParents>(`family/parents/${id}/${action}/`, share ? { share } : {}),
};

export const shortDate = (iso: string) => new Date(iso).toLocaleDateString("en-US", { month: "short", day: "numeric" });
