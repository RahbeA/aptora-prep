import { api } from "./api";

export type AssessmentRow = {
  key: string;
  name: string;
  exam: string;
  type: "Diagnostic" | "Full-length" | "Section test";
  length: string;
  status: "done" | "progress" | "new" | "soon";
  result: string;
  to?: string;
  cta?: string;
  start?: "sat" | "act";
};
export type Assessments = {
  rows: AssessmentRow[];
  latest: { id: number; exam: string; date: string; low: number; high: number; score?: number | null; prev: { low: number; high: number; score?: number | null } | null } | null;
  next: { title: string; meta: string; cta: string; to?: string; start?: "sat" | "act" };
};

export type DomainRow = { slug: string; name: string; weight: number | null; answered: number; pct: number | null; skills: number; mastered: number };
export type ProgressData = {
  exam: "sat" | "act";
  exam_label: string;
  score: { low: number; high: number; now: number; start: number; start_date: string; score?: number | null; start_score?: number | null; goal: number | null; scale: [number, number]; count: number; days_left: number | null } | null;
  sections: { name: string; course: string; rows: DomainRow[] }[];
  cards: { kind: "best" | "focus" | "new"; title: string; desc: string; course?: string }[];
  streak: { current: number; best: number; studied: number; days: number };
  weeks: { label: string; days: { date: string; minutes: number | null; today: boolean }[] }[];
  goal_minutes: number;
  tests: { id: number; name: string; date: string; low: number; high: number; score?: number | null; delta: number | null }[];
};

export type Goals = {
  goal_minutes: number;
  today_minutes: number;
  streak: number;
  best: number;
  days: { date: string; label: string; met: boolean; today: boolean }[];
  weekly: { key: string; label: string; value: number; target: number; unit?: string }[];
  milestones: { steps: { title: string; done: boolean; date?: string | null; progress?: string; next?: boolean }[]; test: { title: string; date: string; days: number } | null };
  personal: { id: number; text: string; done: boolean }[];
};

export type Achievements = {
  groups: { name: string; items: { key: string; name: string; desc: string; icon: string; earned: string | null; current: number; total: number }[] }[];
  earned: number;
  total: number;
  latest: { name: string; desc: string; earned: string } | null;
};

export type Card = { id: string; deck: string; deck_name: string; front: string; back: string; example: string; is_new: boolean; next: { good: number; easy: number } };
export type Flashcards = {
  queue: Card[];
  decks: { slug: string; name: string; icon: string; meta: string; total: number; due: number; new: number; pct: number }[];
  strength: { long: number; reviewing: number; learning: number; new: number };
  deck: string | null;
  mistake_cards: number;
};

export type ObbyStatus = { state: "locked" | "open" | "played"; goal_minutes: number; minutes_today: number; coins_today: number | null; coins_total: number };
export type Game = { slug: string; name: string; category: string; desc: string; skill: string; skill_name: string; difficulty: number; icon: string; best: number | null; rounds: number; subject?: "math" | "english" | null };
export type GamesData = {
  games: Game[];
  daily: string;
  /** The student's weaker subject, once there are enough answers in both to compare. */
  focus?: "math" | "english" | null;
  recent: { game: string; slug: string; date: string; score: number; correct: number; answered: number; best: boolean }[];
};
export type RoundResult = { best: number; previous_best: number; is_best: boolean; first: boolean; xp: number };

const L = "learning";
export const progressApi = {
  assessments: () => api<Assessments>(`${L}/assessments/`),
  startDiagnostic: (exam: string) => api<{ id: number }>(`${L}/diagnostic/start/`, { exam }),
  progress: (exam: string) => api<ProgressData>(`${L}/progress/?exam=${exam}`),
  goals: () => api<Goals>(`${L}/goals/`),
  addGoal: (text: string) => api<{ id: number; text: string; done: boolean }>(`${L}/goals/personal/`, { text }),
  setGoal: (id: number, data: { done?: boolean; delete?: boolean }) => api<unknown>(`${L}/goals/personal/${id}/`, data),
  achievements: () => api<Achievements>(`${L}/achievements/`),
  flashcards: (deck?: string | null) => api<Flashcards>(`${L}/flashcards/${deck ? `?deck=${deck}` : ""}`),
  rate: (card: string, rating: "again" | "good" | "easy", elapsed: number) => api<{ interval: number; due_on: string }>(`${L}/flashcards/rate/`, { card, rating, elapsed }),
  games: () => api<GamesData>(`${L}/games/`),
  obby: () => api<ObbyStatus>(`${L}/obby/`),
  obbyStart: () => api<ObbyStatus>(`${L}/obby/start/`, {}),
  obbyFinish: (coins: number) => api<ObbyStatus>(`${L}/obby/finish/`, { coins }),
  gameItems: (slug: string) => api<{ items: import("../content/games").BankItem[] }>(`${L}/games/${slug}/items/`),
  round: (slug: string, data: { score: number; correct: number; answered: number; best_streak: number; daily: boolean; seconds?: number }) => api<RoundResult>(`${L}/games/${slug}/rounds/`, data),
};

export const days = (n: number) => (n === 1 ? "1 day" : `${n} days`);
