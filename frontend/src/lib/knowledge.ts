import { api } from "./api";
import type { StartOptions } from "./practice";

/** Lane 6 knowledge model: /api/knowledge/ (docs/knowledge-model.md). */
export type TopSkill = { skill: string; title: string; points: number; questions: number; p_known: number };
export type PredictedSection = { section: "ENG" | "MATH" | "READ"; name: string; score: number; low: number; high: number; top_skills: TopSkill[] };
export type PredictedScore = {
  label: string;
  note: string;
  test: "ACT";
  form: string;
  composite: { score: number; low: number; high: number };
  sections: PredictedSection[];
  evidence: number;
  /** Real answers behind it: applied Answer rows with a pick or typed text (blanks and graph-only saves excluded). */
  answers: number;
  /** How many skills the evidence touched. */
  skills_seen: number;
  ready: boolean;
};
export type Habit = {
  section: string;
  section_name: string;
  flag: string;
  label: string;
  sentence: string;
  /** `start`, when set, is the practice session to open (a timed set: mode "timed" and its subject), as next-up sends it. */
  fix: { kind: "strategy" | "video" | "timed_set"; title: string; minutes: number | null; to: string; start: StartOptions | null } | null;
};
export type Behaviors = { test: string; flags: string[]; sections: Record<string, { flags: Record<string, unknown>; items: number }>; habits: Habit[] };

/** A recommender pick (knowledge/recommender.py Pick.as_dict): next-up's one pick and every plan v1 item. */
export type PickKind =
  | "diagnostic" | "full_length" | "section_test" | "strategy" | "review" | "timed_set"
  | "lesson" | "video" | "simulator" | "game" | "practice" | "course";
export type Pick = {
  kind: PickKind;
  title: string;
  /** One sentence saying why, built only from the facts the pick was made from. */
  reason: string;
  minutes: number | null;
  /** The app page it opens. */
  to: string;
  /** When set, the practice session to start directly (POST /api/learning/practice/sessions/). */
  start?: StartOptions;
  skill?: string;
  for_skill?: string;
  /** Predicted ACT composite points if mastered, when known. */
  points?: number;
  /** Nothing else had content yet: a stand-in (mixed practice or the course page), not a skill pick. */
  fallback?: true;
};
export type NextUp = {
  test: "ACT" | "SAT";
  /** null when the pick is a gate (the diagnostic or a due full-length test). */
  basis: "predicted_points" | "weakness" | null;
  daily_goal: { minutes: number; done: number; met: boolean };
  pick: Pick | null;
};
export type PlanOn = {
  enabled: true;
  test: "ACT" | "SAT";
  basis: "predicted_points" | "weakness" | null;
  daily_minutes: number;
  budget_minutes: number;
  limit_minutes: number;
  done_minutes: number;
  goal_met: boolean;
  total_minutes: number;
  items: Pick[];
};
/** Plan v1 (knowledge/plan.py): `enabled` is false while the `plan_v1` flag is off for this student. */
export type KnowledgePlan = { enabled: false; items: [] } | PlanOn;
export type DxPriority = {
  section: string;
  category: string;
  label: string;
  status: string;
  est_section_gain: number;
  /** The pick that works on it, or null when nothing on its skills has content yet. */
  pick: Pick | null;
};

export const knowledgeApi = {
  predicted: () => api<PredictedScore>("knowledge/predicted-score/"),
  behaviors: (test: "ACT" | "SAT") => api<Behaviors>(`knowledge/behaviors/?test=${test}`),
  nextUp: () => api<NextUp>("knowledge/next-up/"),
  plan: () => api<KnowledgePlan>("knowledge/plan/"),
  dxPriorities: (attempt: number | string) => api<{ attempt: number; priorities: DxPriority[] }>(`knowledge/dx-priorities/${attempt}/`),
};

/** The button label for a pick. */
export const PICK_CTA: Record<PickKind, string> = {
  diagnostic: "Start diagnostic", full_length: "Start practice test", section_test: "Start section test", strategy: "Start lesson",
  review: "Start review", timed_set: "Start timed set", lesson: "Start lesson", video: "Watch video", simulator: "Open simulator",
  game: "Play game", practice: "Start practice", course: "Open your course",
};

/** A pick's title without its "Lesson: " style prefix, for headings. */
export const pickHeading = (p: Pick) => p.title.replace(/^(Lesson|Practice|Watch|Strategy): /, "");
