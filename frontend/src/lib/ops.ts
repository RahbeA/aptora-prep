import { useEffect, useSyncExternalStore } from "react";
import { api, ApiError } from "./api";
import type { PQuestion } from "./practice";

const O = "ops";

export type Admin = {
  id: number; name: string; first_name: string; last_name: string; email: string; role: "owner" | "admin"; color: string;
  totp_enabled: boolean; require_2fa: boolean; needs_2fa_setup: boolean; pending_email: string; recovery_left: number; env: string;
  prefs: { timezone: string; range: "7" | "30" | "90"; density: "compact" | "comfortable"; alert_risk: boolean };
};

// ---- Signed-in admin store ----
type State = { admin: Admin | null; loaded: boolean };
let state: State = { admin: null, loaded: false };
const subs = new Set<() => void>();
const set = (s: Partial<State>) => {
  state = { ...state, ...s };
  subs.forEach((l) => l());
};
export const setAdmin = (admin: Admin | null) => set({ admin, loaded: true });
export async function loadAdmin() {
  try {
    setAdmin((await api<{ admin: Admin }>(`${O}/auth/me/`)).admin);
  } catch (e) {
    if (e instanceof ApiError && e.status === 403 && /two-factor/i.test(e.message)) return;
    setAdmin(null);
  }
}
export function useAdmin() {
  const s = useSyncExternalStore((l) => (subs.add(l), () => subs.delete(l)), () => state, () => state);
  useEffect(() => {
    if (!state.loaded) void loadAdmin();
  }, []);
  return s;
}

// ---- Types ----
export type Kpis = { signups_students: number; signups_parents: number; dau: number; wau: number; mau: number; minutes: number; questions: number; lessons: number; diagnostics: number };
export type Analytics = {
  range: { from: string; to: string; days: number; prev_from: string; prev_to: string }; students: number; kpis: Kpis; prev: Kpis;
  series: { date: string; signups: number; active: number }[]; funnel: { step: string; n: number; note?: string }[];
  cohorts: { week: string; size: number; weeks: (number | null)[] }[]; heat: number[][];
  skills: { id: number; name: string; slug: string; exam: string; n: number; pct: number }[];
  missed: { id: number; slug: string; prompt: string; skill: string; n: number; miss: number }[];
  mastery: { level: string; n: number }[]; games: { slug: string; name: string; n: number }[]; cards: number;
  links: { status: string; n: number }[]; digests: { kind: string; n: number }[];
};

export type Field = { name: string; type: "fk" | "bool" | "datetime" | "date" | "number" | "json" | "text"; private: boolean; email: boolean; to: string | null };
export type TableInfo = { key: string; label: string; count: number; fields: Field[]; default: string[] };
export type Filter = { field: string; op: string; value: string };
export type FkCell = { id: number; label: string; table: string | null };
export type Row = Record<string, unknown> & { _id: number; _revealed: boolean };

export type AuditItem = {
  id: number; at: string; actor_type: string; actor: string; action: string; target_type: string; target_id: string; target: string;
  reason: string; ip: string | null; device: string; before: unknown; after: unknown; risk: boolean; pinned: boolean;
};

export type ContentNode = { key: string; label: string; draft?: boolean; archived?: boolean; new?: boolean; difficulty?: string; diagnostic?: boolean };
export type Tree = {
  exams: { exam: string; label: string; sections: (ContentNode & { domains: (ContentNode & { skills: (ContentNode & { lessons: ContentNode[]; questions: ContentNode[] })[] })[] })[] }[];
  decks: (ContentNode & { count: number })[]; games: (ContentNode & { bank: boolean; count: number })[]; drafts: number;
};
export type Kind = "section" | "domain" | "skill" | "lesson" | "question" | "deck" | "game";
export type Item = {
  kind: Kind; key: string; label: string; live: Record<string, unknown> | null; draft: Record<string, unknown> | null; draft_by: string | null; draft_at: string | null;
  archived: boolean; edited: boolean; new: boolean; errors: string[]; mode?: "binary" | "choice"; generated?: boolean;
  status?: "draft" | "published" | null; publish_problems?: string[];
  versions: { number: number; at: string; by: string; note: string; data: Record<string, unknown> }[];
  used_in?: { diagnostic: boolean; lessons: string[]; practice: boolean };
  stats?: { n: number; right: number; n30: number; r30: number; picks: Record<string, number> };
  /** Structured kinds (spot the mistake, graph, …) live in course files; the editor only previews them. */
  read_only?: boolean;
  public?: PQuestion;
};
export type Lists = {
  skills: { key: string; label: string; unit: string; exam: string; prereqs: string[] }[]; domains: { key: string; label: string }[];
  chapters: { key: string; label: string }[]; checks: { key: string; label: string }[];
};

export type UserCard = { id: number; name: string; email: string; role: string; active: boolean; joined: string; verified: boolean };

const qs = (p: Record<string, string | number | undefined | null>) =>
  Object.entries(p).filter(([, v]) => v !== undefined && v !== null && v !== "").map(([k, v]) => `${k}=${encodeURIComponent(String(v))}`).join("&");

export const ops = {
  login: (email: string, password: string, code?: string) => api<{ admin?: Admin; needs_code?: boolean }>(`${O}/auth/login/`, { email, password, code }),
  logout: () => api(`${O}/auth/logout/`, {}),
  invite: (token: string) => api<{ email: string; role: string }>(`${O}/auth/invite/?token=${encodeURIComponent(token)}`),
  acceptInvite: (token: string, name: string, password: string) => api<{ admin: Admin }>(`${O}/auth/invite/`, { token, name, password }),
  analytics: (p: Record<string, string>) => api<Analytics>(`${O}/analytics/?${qs(p)}`),
  search: (q: string) => api<{ results: { type: string; label: string; meta: string; to: string }[] }>(`${O}/search/?q=${encodeURIComponent(q)}`),
  tables: () => api<{ groups: { group: string; tables: TableInfo[] }[] }>(`${O}/db/tables/`),
  table: (t: string, p: Record<string, string | number>) => api<{ total: number; page: number; pages: number; rows: Row[] }>(`${O}/db/${t}/?${qs(p)}`),
  tableCsvUrl: (t: string, p: Record<string, string | number>) => `/api/${O}/db/${t}/?${qs({ ...p, format: "csv" })}`,
  row: (t: string, id: number | string) => api<{ row: Row; related: { table: string; label: string; field: string; count: number }[]; private: string[]; owner: number | null; messages?: { role: string; text: string; at: string }[] }>(`${O}/db/${t}/${id}/`),
  reveal: (table: string, row_id: string | number, reason: string) => api<{ expires: string }>(`${O}/db/reveal/`, { table, row_id, reason }),
  user: (id: number | string) => api<UserDetail>(`${O}/db/users/${id}/`),
  publishQueue: () => api<PublishQueue>(`${O}/publish-queue/`),
  publishUnit: (unit: string) => api<PublishUnit>(`${O}/publish-queue/${encodeURIComponent(unit)}/`),
  unitAction: (unit: string, action: "publish" | "unpublish", body: { confirm: string; reason: string; lessons: number; questions: number; content_hash: string }) =>
    api<PublishUnit & { changed: { lessons: number; questions: number; decks: number } }>(`${O}/publish-queue/${encodeURIComponent(unit)}/${action}/`, body),
  forms: () => api<FormsData>(`${O}/content/forms/`),
  setFormUsage: (codes: string[], usage: FormUsage, reason: string) => api<FormsData & { changed: number }>(`${O}/content/forms/`, { codes, usage, reason }),
  tree: () => api<Tree>(`${O}/content/tree/`),
  lists: () => api<Lists>(`${O}/content/lists/`),
  item: (kind: string, key: string) => api<Item>(`${O}/content/${kind}/${key}/`),
  saveDraft: (kind: string, key: string, data: unknown) => api<Item>(`${O}/content/${kind}/${key}/`, { data }),
  itemAction: (kind: string, key: string, action: string, body: Record<string, unknown> = {}) => api<Item>(`${O}/content/${kind}/${key}/${action}/`, body),
  /** Owner only: show a lesson to students (with its deck and questions) or hide it again. */
  lessonStatus: (key: string, status: "draft" | "published", reason: string) => api<Item>(`${O}/content/lesson/${key}/status/`, { status, reason }),
  newItem: (kind: string, parent: string) => api<Item>(`${O}/content/new/`, { kind, parent }),
  bulk: (body: Record<string, unknown>) => api<{ updated: number; tree: Tree }>(`${O}/content/bulk/`, body),
  contentSearch: (q: string) => api<{ results: { kind: Kind; key: string; label: string; meta: string }[] }>(`${O}/content/search/?q=${encodeURIComponent(q)}`),
  audit: (p: Record<string, string>) => api<{ items: AuditItem[]; total: number; page: number; pages: number; pinned: AuditItem[]; facets: { actions: string[]; target_types: string[] }; saved: { id: number; name: string; query: Record<string, string> }[] }>(`${O}/audit/?${qs(p)}`),
  auditCsvUrl: (p: Record<string, string>) => `/api/${O}/audit/?${qs({ ...p, format: "csv" })}`,
  pin: (id: number) => api<{ pinned: boolean }>(`${O}/audit/${id}/pin/`, {}),
  saveSearch: (name: string, query: Record<string, string>) => api<{ id: number }>(`${O}/audit/searches/`, { name, query }),
  deleteSearch: (id: number) => api(`${O}/audit/searches/${id}/delete/`, {}),
  control: () => api<ControlData>(`${O}/control/`),
  setControl: (body: Record<string, unknown>) => api<ControlData>(`${O}/control/`, body),
  flag: (body: Record<string, unknown>) => api<{ flags: Flag[] }>(`${O}/control/flags/`, body),
  users: (q: string) => api<{ users: UserCard[] }>(`${O}/control/users/?q=${encodeURIComponent(q)}`),
  userAction: (id: number, action: string, body: Record<string, unknown> = {}) => api<{ user?: UserCard; links?: { id: number; parent: string; student: string; status: string }[]; data?: unknown; deleted?: boolean }>(`${O}/control/users/${id}/${action}/`, body),
  jobs: () => api<Jobs>(`${O}/control/jobs/`),
  runJob: (dry_run: boolean, reason: string) => api<Jobs>(`${O}/control/jobs/`, { dry_run, reason }),
  health: () => api<Health>(`${O}/control/health/`),
  tutorTest: () => api<{ ok: boolean; message: string }>(`${O}/control/tutor-test/`, {}),
  admins: () => api<AdminsData>(`${O}/admins/`),
  inviteAdmin: (email: string, role: string) => api<AdminsData>(`${O}/admins/invite/`, { email, role }),
  inviteAction: (id: number, action: string) => api<AdminsData>(`${O}/admins/invites/${id}/${action}/`, {}),
  adminAction: (id: number, action: string, body: Record<string, unknown> = {}) => api<AdminsData>(`${O}/admins/${id}/${action}/`, body),
  profile: (body: Record<string, unknown>) => api<{ admin: Admin }>(`${O}/settings/profile/`, body),
  email: (email: string, password: string) => api<{ admin: Admin }>(`${O}/settings/email/`, { email, password }),
  emailConfirm: (code: string) => api<{ admin: Admin }>(`${O}/settings/email/confirm/`, { code }),
  password: (current: string, next: string) => api(`${O}/settings/password/`, { current, new: next }),
  twoFactor: (step: string, body: Record<string, unknown> = {}) => api<{ admin?: Admin; secret?: string; uri?: string; recovery_codes?: string[] }>(`${O}/settings/2fa/${step}/`, body),
  sessions: () => api<{ sessions: SessionRow[] }>(`${O}/settings/sessions/`),
  revokeSession: (id: number) => api<{ sessions: SessionRow[] }>(`${O}/settings/sessions/${id}/revoke/`, {}),
};

export type UserDetail = {
  user: UserCard; profile: { role: string | null; grade: string };
  study: null | { exam: string; test_date: string | null; target: number | null; daily_minutes: number; study_days: string; xp: number; onboarded: boolean };
  diagnostics: { exam: string; date: string; low: number; high: number }[]; mastery: { course: string; levels: number[]; total: number }[];
  activity: { when: string; icon: string; text: string }[]; links: { id: number; parent: string; student: string; status: string }[];
  notifications: { title: string; at: string; read: boolean }[]; audit: { id: number; at: string; action: string; actor: string; reason: string }[];
  private: { revealed: boolean; tutor_chats: number; notes: number; goals: number; items: { kind: string; text: string; id: number }[] };
  stats: { answers: number; lessons: number; minutes: number };
};
export type SolverState = "ok" | "resolved" | "missing" | "disagree" | "key_changed";
export type QueueUnit = {
  code: string; name: string; test: string; section: string; group: number; points: number; dependents: number; priority: number | null;
  lessons: number; questions: number; blockers: number; ready: boolean;
  solver: { ok: number; resolved: number; missing: number; disagree: number; key_changed: number; total: number };
};
export type PublishQueue = { rule: string; basis: string; current: QueueUnit | null; upcoming: QueueUnit[] };
export type Solver = { answer: unknown; work: string } | null;
export type PQuestionReview = {
  slug: string; kind: string; difficulty: string; skill: string; status: string; console_edited: boolean;
  passage: string; prompt: string; table: { headers: string[]; rows: string[][] } | null; choices: string[]; answer: number;
  spr_answers: string[] | null; data: unknown; key: unknown; key_text: string; explanation: string;
  feedback: Record<string, string>; trap_codes: Record<string, string>;
  solver: { state: SolverState; problems: string[]; warnings: string[]; a: Solver; b: Solver; agree: boolean | null; notes: string; stored_key: unknown; resolved: { by: string; note: string } | null };
};
export type StepText = { kind: string; label: string; title: string; fields: { name: string; lines: string[] }[] };
export type LessonReview = {
  slug: string; title: string; minutes: number; status: string; console_edited: boolean; skills: string[];
  solutions_file: { path: string; state: string }; problems: string[]; steps: StepText[];
  flashcards: { front: string; back: string; example: string }[]; questions: PQuestionReview[];
};
export type PublishUnit = {
  unit: { code: string; name: string; test: string; section: string; strategy: boolean; whole_test: boolean };
  counts: { lessons: number; questions: number; published_lessons: number };
  sample: { questions: string[]; lesson: string | null; percent: number };
  lessons: LessonReview[]; blockers: string[]; can_publish: boolean; can_unpublish: boolean; content_hash: string;
};
export type FormUsage = "assessment" | "practice";
export type FormsData = {
  forms: { code: string; exam: string; usage: FormUsage; questions: number; answers: number; sections: { name: string; questions: number; minutes: number }[] }[];
  usages: { key: FormUsage; label: string }[];
};
export type Flag = { id: number; key: string; description: string; enabled: boolean; rollout: number; updated_at: string };
export type ControlData = {
  config: {
    maintenance: boolean; signups_open: boolean; invites_open: boolean; tutor_enabled: boolean; email_enabled: boolean;
    maintenance_message: string; maintenance_until: string; banner_text: string; banner_audience: string; banner_tone: string;
    banner_start: string | null; banner_end: string | null; env_maintenance: boolean; provider: string; provider_ready: boolean; email_backend: string;
  };
  flags: Flag[];
};
export type JobRunRow = { id: number; job: string; started: string; finished: string | null; ok: boolean; dry_run: boolean; sent: number; output: string; by: string };
export type Jobs = { runs: JobRunRow[]; last_scheduled: JobRunRow | null };
export type Health = {
  api: string; db_vendor: string; db_bytes: number | null; server_errors_24h: number; email_failures_24h: number; debug: boolean;
  days: { date: string; server: number; email: number }[]; recent: { kind: string; path: string; message: string; at: string }[];
};
export type SessionRow = { id: number; ip: string | null; device: string; created: string; last_seen: string; current: boolean };
export type AdminsData = {
  admins: { id: number; name: string; email: string; role: "owner" | "admin"; color: string; totp_enabled: boolean; require_2fa: boolean; active: boolean; last_sign_in: string | null; me: boolean; sessions: SessionRow[] }[];
  invites: { id: number; email: string; role: string; created: string; expires: string; expired: boolean; by: string }[];
  owners: number; can_manage: boolean;
};

// ---- Formatting helpers ----
export const num = (n: number) => n.toLocaleString("en-US");
export const when = (iso: string | null | undefined, withTime = true) =>
  !iso ? "—" : new Date(iso).toLocaleString("en-US", withTime ? { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" } : { month: "short", day: "numeric", year: "numeric" });
export const ago = (iso: string | null) => {
  if (!iso) return "never";
  const m = Math.round((Date.now() - new Date(iso).getTime()) / 60000);
  if (m < 1) return "just now";
  if (m < 60) return `${m}m ago`;
  if (m < 1440) return `${Math.round(m / 60)}h ago`;
  return `${Math.round(m / 1440)}d ago`;
};
export const device = (ua: string) => {
  if (!ua) return "Unknown device";
  const b = /Edg\//.test(ua) ? "Edge" : /Chrome\//.test(ua) ? "Chrome" : /Firefox\//.test(ua) ? "Firefox" : /Safari\//.test(ua) ? "Safari" : "Browser";
  const os = /iPhone|iPad/.test(ua) ? "iOS" : /Android/.test(ua) ? "Android" : /Mac OS X/.test(ua) ? "macOS" : /Windows/.test(ua) ? "Windows" : /Linux/.test(ua) ? "Linux" : "";
  return os ? `${b} on ${os}` : b;
};
export function downloadCsv(name: string, rows: (string | number | null | undefined)[][]) {
  const text = rows.map((r) => r.map((v) => {
    const s = v === null || v === undefined ? "" : String(v);
    return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  }).join(",")).join("\n");
  const url = URL.createObjectURL(new Blob([text], { type: "text/csv" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = `${name}.csv`;
  a.click();
  URL.revokeObjectURL(url);
}
