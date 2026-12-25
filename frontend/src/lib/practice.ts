import { api } from "./api";
import type { Table } from "./learning";

export type Diff = "easy" | "medium" | "hard";
/** Question kinds, graded on the server (backend/learning/graders.py). */
export type QKind = "mcq" | "spr" | "spot_mistake" | "highlight" | "tap_fix" | "order" | "graph" | "match";
/** A student's answer in the server's shape for its kind, e.g. {choice: 2} or {order: [2, 0, 1]}. */
export type QResponse = Record<string, unknown>;
/** 1 guessing, 2 fairly sure, 3 certain. */
export type Confidence = 1 | 2 | 3;

/** What a student sees before answering (practice.public). Never the answer key. */
export type PQuestion = {
  id: number;
  kind: QKind;
  data: Record<string, unknown>;
  passage: string;
  table: Table;
  prompt: string;
  choices: string[];
  spr: boolean;
  math: boolean;
  difficulty: Diff;
  tag: string;
  exam: string;
  skill: { slug: string; name: string };
};
/** Sent only after answering (practice.reveal). */
export type Reveal = {
  correct: boolean;
  kind: QKind;
  /** The graded response, as the server read it. */
  response: QResponse;
  /** The key for structured kinds, so the player can mark the right parts. */
  solution: Record<string, unknown> | null;
  trap: { code: string; text: string } | null;
  answer: number | null;
  answer_label: string;
  explanation: string;
  wrongs: { label: string; text: string }[];
  yours: string;
  why: string;
  lesson: { slug: string; title: string } | null;
};
export type SessionQuestion = PQuestion & { answered?: { choice: number | null; text: string; response: QResponse; correct?: boolean }; reveal?: Reveal };
export type Session = {
  id: number;
  mode: string;
  title: string;
  questions: SessionQuestion[];
  flagged: number[];
  current: number;
  time_limit: number | null;
  seconds: number;
  finished: boolean;
  deferred: boolean;
  /** Mastery checks only: right answers needed to pass, and the lesson it belongs to. */
  mastery: { need: number; lesson: string | null } | null;
};
export type AnswerResult = { saved: true } | { correct: boolean; first: boolean; reveal: Reveal; moved: { skill: string; to: string }[] };
export type Finish = {
  correct: number;
  answered: number;
  total: number;
  seconds: number;
  flagged: number;
  missed: number;
  bonus_xp: number;
  /** XP this session really paid out (right answers plus any daily bonus). */
  xp: number;
  /** This session's minutes, and today's total against the student's own daily goal. */
  goal: { added_minutes: number; today_minutes: number; goal_minutes: number };
  /** Right answers by skill, for the questions answered. */
  skills: { slug: string; name: string; right: number; total: number }[];
  mode: string;
  results: { id: number; prompt: string; skill: string; correct: boolean | null; reveal: Reveal | null }[];
  mastery: MasteryResult | null;
};
/** A mastery check's result. Levels are the skills' current mastery, updated by the normal answer path. */
export type MasteryResult = {
  passed: boolean; right: number; total: number; need: number; lesson: string | null; weakest: string | null;
  skills: { slug: string; name: string; right: number; total: number; level: number; level_name: string }[];
  review: { slug: string; title: string; minutes: number }[];
};

export type PracticeHome = {
  exam_label: string;
  total: number;
  pick: { skills: string[]; length: number; minutes: number };
  due: number;
  to_review: number;
  timed: { questions: number; minutes: number };
  subjects: { slug: string; title: string; skills: { slug: string; name: string; unit: string; level: number; questions: number }[] }[];
  daily: { done: boolean; started: boolean; streak: number };
};
export type SearchResult = PQuestion & { status: "correct" | "missed" | null; saved: boolean; preview: string };

export type ReviewData = {
  items: {
    id: number;
    question: number;
    exam: string;
    skill: { slug: string; name: string };
    times: number;
    missed: boolean;
    when: string | null;
    recent: boolean;
    text: string;
    prompt: string;
    yours: string | null;
    correct: string;
    why: string;
    saved: boolean;
    progress: number;
  }[];
  to_review: number;
  due: number;
  cleared_week: number;
  cleared_prev_week: number;
  focus: { skill: string; misses: number } | null;
  skills: { slug: string; name: string; count: number }[];
};

export type StartOptions = {
  mode: "pick" | "custom" | "skill" | "review" | "quick" | "timed" | "question" | "daily" | "mastery";
  skill?: string;
  /** Mastery checks: the lesson and step whose settings the server uses. */
  lesson?: string;
  step?: number;
  question?: number;
  subject?: string;
  focus?: "weak" | "mistakes" | "new" | "any";
  length?: number;
  level?: "mixed" | "easy" | "medium" | "hard";
};

export type TutorLobby = {
  enabled: boolean;
  exam_label: string;
  facts: string[];
  missed: number;
  latest_miss: number | null;
  weakest: string | null;
  daily: { done: boolean; streak: number };
  recent: { id: number; title: string; updated: string }[];
};
export type TutorMessage = { id: number; role: "user" | "assistant"; text: string; problem: PQuestion | null };
export type Conversation = {
  id: number;
  title: string;
  hints: number;
  xp: number;
  enabled: boolean;
  context: { tag: string; text: string; yours: string | null; correct: string; question: number } | null;
  messages: TutorMessage[];
};

const P = "learning/practice";
export const practiceApi = {
  home: () => api<PracticeHome>(`${P}/`),
  search: (q: string) => api<{ results: SearchResult[] }>(`${P}/questions/?q=${encodeURIComponent(q)}`),
  save: (id: number, saved: boolean) => api<{ ok: true }>(`${P}/questions/${id}/save/`, { saved }),
  start: (o: StartOptions) => api<{ id: number }>(`${P}/sessions/`, o),
  session: (id: number | string) => api<Session>(`${P}/sessions/${id}/`),
  answer: (id: number, data: { question: number; response: QResponse; confidence?: Confidence; elapsed?: number; current?: number }) =>
    api<AnswerResult>(`${P}/sessions/${id}/answer/`, data),
  flag: (id: number, question: number, flagged: boolean) => api<{ flagged: number[] }>(`${P}/sessions/${id}/flag/`, { question, flagged }),
  finish: (id: number, elapsed: number) => api<Finish>(`${P}/sessions/${id}/finish/`, { elapsed }),
  review: () => api<ReviewData>("learning/review/"),
};

const T = "learning/tutor";
export const tutorApi = {
  lobby: () => api<TutorLobby>(`${T}/`),
  start: (kind: "mistake" | "concept" | "plan" | "free", extra: { question?: number; text?: string } = {}) =>
    api<{ id: number }>(`${T}/conversations/`, { kind, ...extra }),
  get: (id: number | string) => api<Conversation>(`${T}/conversations/${id}/`),
  send: (id: number, text: string, kind?: string) => api<Conversation>(`${T}/conversations/${id}/messages/`, { text, kind }),
  action: (id: number, action: "answer" | "similar") => api<Conversation>(`${T}/conversations/${id}/${action}/`, {}),
  check: (id: number, question: number, choice: number | null, text = "") =>
    api<{ correct: boolean; xp: number; reveal: Reveal }>(`${T}/conversations/${id}/check/`, { question, choice, text }),
};

export const mmss = (s: number) => `${String(Math.floor(Math.max(0, s) / 60)).padStart(2, "0")}:${String(Math.max(0, s) % 60).padStart(2, "0")}`;
