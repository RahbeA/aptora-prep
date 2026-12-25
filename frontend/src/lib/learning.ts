import { useEffect, useSyncExternalStore } from "react";
import { api } from "./api";

export type ExamGoal = "sat" | "act" | "both" | "unsure";
/** A test-date preset from backend learning/content/test_dates.py PRESETS. `date` stays null until the day is announced. */
export type TestPreset = { key: string; exam: "act" | "sat"; label: string; month: string; date: string | null };
export type StudyProfile = {
  exam: ExamGoal;
  test_date: string | null;
  /** "" (not chosen), "national" (test_date is a national date), "not_booked", or a preset key such as "ky_state_2027". */
  test_preset: string;
  preset?: TestPreset | null;
  current_score: number | null;
  school: string;
  target_score: number | null;
  study_days: string;
  daily_minutes: number;
  lead_exam?: "sat" | "act" | "";
  onboarded: boolean;
};
export type ProfileResponse = {
  profile: StudyProfile;
  test_dates: Record<"sat" | "act", string[]>;
  presets: TestPreset[];
  diagnostic: Record<"sat" | "act", { questions: number; minutes: number; domains: number; optional_minutes?: number }>;
};

export type PlanItem = { kind: "lesson" | "practice" | "review"; title: string; meta: string; to: string };
export type Summary = {
  onboarded: boolean;
  exam: ExamGoal;
  exam_label: string;
  lead_exam?: "sat" | "act" | "";
  test_date: string | null;
  days_left: number | null;
  target_score: number | null;
  goal_minutes: number;
  today_minutes: number;
  streak: number;
  best_streak: number;
  week: { date: string; day: string; met: boolean; today: boolean }[];
  xp: number;
  level: number;
  level_floor: number;
  level_ceiling: number;
  diagnostic: { status: "none" } | { status: "in_progress"; id: number; exam?: string; done?: number; total?: number; unit?: "questions" | "sections"; time_left?: number | null } | { status: "submitted"; id: number; exam?: string; low: number; high: number; score?: number };
  path: { label: string; mastered_pct: number; learning_pct: number; skills: number };
  plan: PlanItem[];
  unread: number;
};

export type Table = { headers: string[]; rows: string[][]; caption?: string } | null;
/** passage_ref: the highlighter's key for this question's passage (adaptive SAT sittings only). */
export type RunnerQuestion = { id: number; section: string; passage: string; table: Table; prompt: string; choices: string[]; math: boolean; spr?: boolean; passage_ref?: string };
/** The open module of an adaptive SAT sitting. time_seconds includes extended time; calculator is true on Math. */
export type RunnerModule = {
  code: string; section: string; title: string; index: number; of: number; last: boolean; time_minutes: number; directions: string; started: boolean;
  time_seconds?: number; extended_time?: boolean; calculator?: boolean;
};
export type Runner = {
  id: number;
  kind: string;
  exam: string;
  exam_label: string;
  status: "in_progress" | "submitted";
  questions: RunnerQuestion[];
  module: RunnerModule | null;
  answers: Record<string, number | string>;
  marked: number[];
  current: number;
  time_limit: number;
  /** For an adaptive SAT module, the server's clock: what is left right now. */
  time_left: number;
  /** Adaptive SAT sittings: the open module's eliminations and highlights, and Math calculator graphs by question id. */
  tools?: TestTools;
  graphs?: Record<string, unknown>;
  extended_time?: boolean;
};

export type Results = {
  id: number;
  kind: string;
  exam: "sat" | "act";
  exam_label: string;
  date: string;
  low: number;
  high: number;
  mid: number;
  correct: number;
  total: number;
  seconds_used: number;
  skills_moved: number;
  sections: { name: string; score: number; domains: { name: string; correct: number; total: number }[] }[];
  strengths: { name: string; correct: number; total: number }[];
  needs_work: { name: string; correct: number; total: number }[];
  missed: {
    n: number; skill: string; passage: string; table: Table; prompt: string; choices: string[]; answer: number | null; yours: number | null; explanation: string;
    spr?: boolean; answer_text?: string; yours_text?: string | null; trap?: string | null;
  }[];
  result?: ActDxResultBody;
  review?: ActDxReviewItem[];
  history: { id: number; date: string; mid: number; label: string }[];
  goal: number | null;
  test_date: string | null;
  plan: PlanItem[];
};

export type ActDxQuestion = {
  id: number;
  num: number;
  letters: string[];
  stem: string;
  choices: string[];
  table: Table;
  boxed: boolean;
  passage_ref: string | null;
  choice: number | null;
  guessed: boolean;
  flagged: boolean;
  time_ms: number | null;
};
export type ActDxPassage = {
  ref: string;
  label: string;
  title: string;
  genre: string;
  source: string;
  paragraphs: string[];
  parts: { label?: string; paragraphs: string[] }[];
  table: { headers: string[]; rows: string[][] } | null;
  tables: { headers: string[]; rows: string[][] }[] | null;
};
export type ActDxResultBody = {
  scorer_version?: string;
  low: number;
  high: number;
  mid: number;
  composite?: { estimate: number; range: [number, number] };
  sections?: Record<string, { questions: number; correct: number; estimate?: number; range?: [number, number]; band?: string }>;
  categories?: { section: string; category: string; label: string; status: string; questions: number; est_section_gain: number }[];
  priorities?: { focus_first: { section: string; category: string; label: string; est_section_gain: number }[] };
  traps?: { habits: { description: string; count: number }[] };
  pacing?: { summary?: string; modules?: { module: string; flags: string[] }[] };
};
export type ActDxReviewItem = {
  section: string;
  section_key: "english" | "math" | "reading" | "science" | string;
  id: number;
  num: number;
  stem: string;
  choices: string[];
  letters: string[];
  yours: string | null;
  answer: string;
  correct: boolean;
  guessed: boolean;
  explanation: string;
  trap: string | null;
  category: string;
  passage: ActDxPassage | null;
  table: Table;
};
/** Test tools kept per sitting (learning/test_tools.py). */
export type Range3 = [number, number, number]; // [paragraph index, start, end] in the paragraph's text
export type TestTools = { highlights: Record<string, Range3[]>; eliminated: Record<string, number[]> };
/** `tab` and `seq` (set when sent) order one tab's writes per question or passage (learning/test_tools.py). */
export type ToolUpdate =
  | { tool: "eliminated"; question: number; choices: number[]; tab?: string; seq?: number }
  | { tool: "highlights"; passage: string; ranges: Range3[]; tab?: string; seq?: number };
export type ActDxState = {
  id: number;
  exam: string;
  status: string;
  phase: "module" | "science_optional" | "done";
  module?: { code: string; section: string; key?: "english" | "math" | "reading" | "science"; stage: string; route: string; optional: boolean; time_minutes: number; directions: string };
  passages?: ActDxPassage[];
  questions?: ActDxQuestion[];
  remaining_seconds?: number;
  started?: boolean;
  expired?: boolean;
  served_modules?: string[];
  flow?: string[];
  progress?: { done: number; current: string; before?: number; total?: number };
  extended_time?: boolean;
  tools?: TestTools;
};
export type ActDxResults = {
  id: number;
  exam: string;
  kind: string;
  status: string;
  served_modules?: string[];
  result: ActDxResultBody;
  review: ActDxReviewItem[];
};

export type ActTestSectionKey = "english" | "math" | "reading" | "science";
/** Free: one full-length test (resumable any time). Pro and Founding 100: all of them. The server decides. */
/** `available`: Pro can be bought; while it can't (no Stripe keys), nothing is gated and can_start_full is true. */
export type ActTestAccess = { available: boolean; pro: boolean; free_full_tests: number; full_tests_started: number; can_start_full: boolean };

export type ActTestForm = {
  code: string;
  sections: { key: ActTestSectionKey; slug: string; name: string; minutes: number; questions: number }[];
  open: { id: number; kind: "full_length" | "section"; section: string | null }[];
  done: { id: number; kind: "full_length" | "section"; section: string | null; composite: number | null; date: string | null }[];
};
export type ActTestState = {
  id: number;
  kind: "full_length" | "section";
  form: string;
  status: string;
  phase: "section" | "done";
  section?: { key: ActTestSectionKey; slug: string; name: string; minutes: number; directions: string; index: number; count: number };
  sections?: { key: ActTestSectionKey; name: string; done: boolean }[];
  started?: boolean;
  question_count?: number;
  remaining_seconds?: number;
  current?: number;
  passages?: ActDxPassage[];
  questions?: (ActDxQuestion & { graph?: unknown })[];
  extended_time?: boolean;
  tools?: TestTools;
};
export type ActTestResults = {
  id: number;
  kind: "full_length" | "section";
  form: string;
  status: string;
  composite: number | null;
  sections: {
    key: ActTestSectionKey; name: string; raw: number; max_raw: number; scale: number; estimated: boolean; seconds: number | null;
    questions: number; answered: number; avg_seconds: number | null; pace_seconds: number | null;
  }[];
  correct: number;
  total: number;
  timed_out: string[];
  submitted_at: string | null;
  skills_missed: { slug: string; name: string; page: boolean; missed: number; blank: number; total: number; section: ActTestSectionKey }[];
  review: ActTestReviewItem[];
  passages: Record<string, ActDxPassage>;
};
export type ActTestReviewItem = {
  section: ActTestSectionKey; id: number; num: number; stem: string; choices: string[]; letters: string[];
  choice: number | null; answer: number; correct: boolean; guessed: boolean; flagged: boolean; time_ms: number | null;
  explanation: string; trap: string | null; passage: string | null; table: Table;
  skill: { slug: string; name: string; page: boolean };
};

export type SatSectionKey = "reading_writing" | "math";
export type SatTestForm = {
  code: string;
  sections: { key: SatSectionKey; slug: string; name: string; minutes: number; questions: number; modules: number }[];
  open: { id: number; kind: "full_length" | "section"; section: string | null }[];
  done: { id: number; kind: "full_length" | "section"; section: string | null; total: number | null; date: string | null }[];
};
export type SatPassage = {
  ref: string; genre: string; source: string; paragraphs: string[]; parts: { label: string; paragraphs: string[] }[];
  intro: string; notes: string[]; table: Table | null;
};
export type SatQuestion = {
  id: number; num: number; letters: string[]; stem: string; choices: string[]; spr: boolean; table: Table | null;
  passage_ref: string | null; choice: number | null; text: string; guessed: boolean; flagged: boolean; time_ms: number | null; graph?: unknown;
};
export type SatTestState = {
  id: number;
  exam: "sat";
  kind: "full_length" | "section";
  form: string;
  status: string;
  phase: "module" | "done";
  section?: { key: SatSectionKey; slug: string; name: string; index: number; count: number };
  module?: { code: string; stage: number; title: string; directions: string; minutes: number };
  steps?: { section: SatSectionKey; name: string; module: number; done: boolean; current: boolean }[];
  after_break?: boolean;
  extended_time?: boolean;
  calculator?: boolean;
  tools?: TestTools;
  started?: boolean;
  question_count?: number;
  remaining_seconds?: number;
  current?: number;
  passages?: SatPassage[];
  questions?: SatQuestion[];
};
export type SatReviewItem = {
  section: SatSectionKey; module: number; id: number; num: number; stem: string; choices: string[]; letters: string[]; spr: boolean;
  choice: number | null; text: string; answer: number | null; spr_answers: string[]; correct: boolean; blank: boolean;
  guessed: boolean; flagged: boolean; time_ms: number | null; explanation: string; trap: string | null; passage: string | null; table: Table;
  skill: { slug: string; name: string; page: boolean };
};
export type SatTestResults = {
  id: number;
  exam: "sat";
  kind: "full_length" | "section";
  form: string;
  status: string;
  total_score: number | null;
  estimated: boolean;
  sections: {
    key: SatSectionKey; name: string; raw: number; max_raw: number; scale: number; tier: string; estimated: boolean; seconds: number | null;
    questions: number; answered: number; avg_seconds: number | null; pace_seconds: number | null;
  }[];
  correct: number;
  total: number;
  timed_out: string[];
  submitted_at: string | null;
  skills_missed: { slug: string; name: string; page: boolean; missed: number; blank: number; total: number; section: SatSectionKey }[];
  review: SatReviewItem[];
  passages: Record<string, SatPassage>;
};

let actDxStartInflight: Promise<ActDxResults & { resumed?: boolean; status?: string }> | null = null;

export const learning = {
  profile: () => api<ProfileResponse>("learning/profile/"),
  saveProfile: (data: Partial<StudyProfile> & { finish?: boolean }) => api<{ profile: StudyProfile }>("learning/profile/", data),
  startDiagnostic: (exam?: "sat" | "act") => api<{ id: number }>("learning/diagnostic/start/", exam ? { exam } : {}),
  startActDiagnostic: () => {
    actDxStartInflight ??= api<ActDxResults & { resumed?: boolean; status?: string }>("learning/act-diagnostic/start/", {}).finally(
      () => { actDxStartInflight = null; },
    );
    return actDxStartInflight;
  },
  actDxState: (id: number | string) => api<ActDxState>(`learning/act-diagnostic/${id}/`),
  actDxBegin: (id: number) => api<ActDxState>(`learning/act-diagnostic/${id}/begin/`, {}),
  actDxAnswer: (id: number, data: { question: number; choice: number | null; guessed: boolean; flagged: boolean; time_ms: number | null }) =>
    api<{ ok: true }>(`learning/act-diagnostic/${id}/answer/`, data, "PUT"),
  actDxTools: (id: number, update: ToolUpdate, signal?: AbortSignal) => api<{ tools: TestTools }>(`learning/act-diagnostic/${id}/tools/`, update, "PUT", signal),
  actDxSubmitModule: (id: number, data: { include_science?: boolean; module?: string } = {}) =>
    api<ActDxState>(`learning/act-diagnostic/${id}/submit-module/`, data),
  actDxResults: (id: number | string) => api<ActDxResults>(`learning/act-diagnostic/${id}/results/`),
  actTests: () => api<{ forms: ActTestForm[]; access: ActTestAccess }>("learning/act-tests/"),
  actTestStart: (form: string, section?: ActTestSectionKey) =>
    api<{ id: number; resumed: boolean }>("learning/act-tests/start/", section ? { form, section } : { form }),
  actTestState: (id: number | string) => api<ActTestState>(`learning/act-tests/${id}/`),
  actTestBegin: (id: number) => api<ActTestState>(`learning/act-tests/${id}/begin/`, {}),
  actTestAnswer: (id: number, data: { question: number; choice: number | null; guessed: boolean; flagged: boolean; time_ms: number | null; current: number }) =>
    api<{ ok: true }>(`learning/act-tests/${id}/answer/`, data, "PUT"),
  actTestPosition: (id: number, current: number) => api<{ ok: true }>(`learning/act-tests/${id}/position/`, { current }, "PUT"),
  actTestGraph: (id: number, question: number, graph: unknown, order?: { tab: string; seq: number }) =>
    api<{ ok: true }>(`learning/act-tests/${id}/graph/`, { question, graph, ...order }, "PUT"),
  actTestTools: (id: number, update: ToolUpdate, signal?: AbortSignal) => api<{ tools: TestTools }>(`learning/act-tests/${id}/tools/`, update, "PUT", signal),
  actTestSubmitSection: (id: number, section: string) => api<ActTestState>(`learning/act-tests/${id}/submit-section/`, { section }),
  actTestResults: (id: number | string) => api<ActTestResults>(`learning/act-tests/${id}/results/`),
  satTests: () => api<{ forms: SatTestForm[]; access: ActTestAccess }>("learning/sat-tests/"),
  satTestStart: (form: string, section?: SatSectionKey) =>
    api<{ id: number; resumed: boolean }>("learning/sat-tests/start/", section ? { form, section } : { form }),
  satTestState: (id: number | string) => api<SatTestState>(`learning/sat-tests/${id}/`),
  satTestBegin: (id: number) => api<SatTestState>(`learning/sat-tests/${id}/begin/`, {}),
  satTestAnswer: (id: number, data: { question: number; choice: number | null; text: string; guessed: boolean; flagged: boolean; time_ms: number | null; current: number }) =>
    api<{ ok: true }>(`learning/sat-tests/${id}/answer/`, data, "PUT"),
  satTestPosition: (id: number, current: number) => api<{ ok: true }>(`learning/sat-tests/${id}/position/`, { current }, "PUT"),
  satTestGraph: (id: number, question: number, graph: unknown, order?: { tab: string; seq: number }) =>
    api<{ ok: true }>(`learning/sat-tests/${id}/graph/`, { question, graph, ...order }, "PUT"),
  satTestTools: (id: number, update: ToolUpdate, signal?: AbortSignal) => api<{ tools: TestTools }>(`learning/sat-tests/${id}/tools/`, update, "PUT", signal),
  satTestSubmitModule: (id: number, module: string) => api<SatTestState>(`learning/sat-tests/${id}/submit-module/`, { module }),
  satTestResults: (id: number | string) => api<SatTestResults>(`learning/sat-tests/${id}/results/`),
  attempt: (id: number | string) => api<Runner>(`learning/attempts/${id}/`),
  save: (id: number, data: { answers?: Record<string, number | string>; marked?: number[]; current?: number; time_left?: number; elapsed?: number; begin?: boolean }) =>
    api<{ ok: true; time_left: number }>(`learning/attempts/${id}/save/`, data),
  attemptTools: (id: number, update: ToolUpdate, signal?: AbortSignal) => api<{ tools: TestTools }>(`learning/attempts/${id}/tools/`, update, "PUT", signal),
  attemptGraph: (id: number, question: number, graph: unknown, order?: { tab: string; seq: number }) =>
    api<{ ok: true }>(`learning/attempts/${id}/graph/`, { question, graph, ...order }, "PUT"),
  submit: (id: number, module?: string) => api<{ id: number; done: boolean }>(`learning/attempts/${id}/submit/`, module ? { module } : {}),
  results: (id: number | string) => api<Results>(`learning/attempts/${id}/results/`),
};

// ---- Shared summary store (nav + dashboard) ----
type State = { status: "idle" | "loading" | "ready" | "error"; data: Summary | null };
let state: State = { status: "idle", data: null };
const listeners = new Set<() => void>();
const set = (s: State) => {
  state = s;
  listeners.forEach((l) => l());
};
let inflight: Promise<void> | null = null;

/** Fetch (or refetch with force) the student summary. */
export function loadSummary(force = false) {
  if (inflight && !force) return inflight;
  if (state.status === "ready" && !force) return Promise.resolve();
  if (state.status !== "ready") set({ ...state, status: "loading" });
  inflight = api<Summary>("learning/summary/")
    .then((data) => set({ status: "ready", data }))
    .catch(() => set({ status: "error", data: state.data }))
    .finally(() => (inflight = null));
  return inflight;
}

if (typeof window !== "undefined") window.addEventListener("aptora:session", () => set({ status: "idle", data: null }));

const SERVER: State = { status: "idle", data: null };

export function useSummary(enabled = true) {
  const s = useSyncExternalStore((l) => (listeners.add(l), () => listeners.delete(l)), () => state, () => SERVER);
  useEffect(() => {
    if (enabled) void loadSummary();
  }, [enabled]);
  return { ...s, reload: () => loadSummary(true) };
}

export const fmtDate = (iso: string, opts: Intl.DateTimeFormatOptions = { month: "long", day: "numeric", year: "numeric" }) =>
  new Date(`${iso}T12:00:00`).toLocaleDateString("en-US", opts);

/**
 * Month-level countdown for a preset with no exact day: whole weeks until the 1st of its month, as "at least N weeks".
 * Never a day count, since the day isn't known. Null once the month has started.
 */
export function monthCountdown(month: string, now = new Date()): string | null {
  const [y, m] = month.split("-").map(Number);
  const weeks = Math.floor((new Date(y, m - 1, 1).getTime() - now.getTime()) / (7 * 86_400_000));
  if (weeks < 1) return null;
  return weeks === 1 ? "at least a week away" : `at least ${weeks} weeks away`;
}
