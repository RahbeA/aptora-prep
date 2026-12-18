import { api } from "./api";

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
  ready: boolean;
};
export type Habit = {
  section: string;
  section_name: string;
  flag: string;
  label: string;
  sentence: string;
  fix: { kind: "strategy" | "video" | "timed_set"; title: string; minutes: number | null; to: string } | null;
};
export type Behaviors = { test: string; flags: string[]; sections: Record<string, { flags: Record<string, unknown>; items: number }>; habits: Habit[] };

export const knowledgeApi = {
  predicted: () => api<PredictedScore>("knowledge/predicted-score/"),
  behaviors: (test: "ACT" | "SAT") => api<Behaviors>(`knowledge/behaviors/?test=${test}`),
};
