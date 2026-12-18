/**
 * Boss Level unit review: a Boss Level that only asks questions from one course-map unit's skills.
 * Open it at /app/games/boss-level?unit=<unit id>. The pool is every tagged question in the game banks whose skill
 * is in that unit, so it grows as items are added. A unit is offered only once its pool is big enough for a fight.
 */
import { BOAT_QUESTIONS, BOSS_FINAL, BOSS_QUESTIONS, KART_QUESTIONS, KART_SHORTCUTS, TOWER_QUESTIONS } from "./content.ts";
import { BEAT_ACE, shuffle, SPRINT } from "./quick.ts";
import { SKILL_UNIT } from "./skills.ts";
import type { Question } from "./types";

/** Course-map units Boss Level can review (unit_title from content/course-map/course-map.csv). */
const UNIT_TITLES: Record<string, string> = {
  "BOTH-MATH-U01": "Linear equations",
  "BOTH-MATH-U04": "Expressions, Exponents and Polynomials",
};
/** End-screen lines for units whose review isn't about minus signs. The Sign Snatcher's own lines are the default. */
const UNIT_END: Record<string, { won: string; lost: string }> = {
  "BOTH-MATH-U04": {
    won: "Every term inside the brackets got its share of the multiplier.",
    lost: "Distributing is where the points went. Multiply every term inside the brackets, signs included, and come back.",
  },
};
/** Fewer distinct questions than this and the six hits would mostly be repeats. */
export const MIN_POOL = 6;

/** Without the game-specific fields, and phrased as a question: a bare equation gets "Solve" in front. */
const plain = ({ text, options, answer, why, skill }: Question): Question => ({ text: /^Solve |\?$/.test(text) ? text : `Solve ${text}`, options, answer, why, skill });
const key = (q: Question) => q.text.replace(/^Solve\s+/i, "").replace(/\s+/g, " ").trim();

/** Every tagged question from the game banks, one per equation, keeping the four-option version where there is one. */
export function bossPool(): Question[] {
  const all = [...BOSS_QUESTIONS, BOSS_FINAL, ...BOAT_QUESTIONS, ...TOWER_QUESTIONS, ...SPRINT.flat(), ...BEAT_ACE, ...KART_QUESTIONS, ...KART_SHORTCUTS];
  const seen = new Map<string, Question>();
  for (const q of all) {
    if (!q.skill) continue;
    const k = key(q);
    const had = seen.get(k);
    if (!had || (had.options.length < 4 && q.options.length >= 4)) seen.set(k, plain(q));
  }
  return [...seen.values()];
}

export type BossUnit = { unit: string; title: string; questions: Question[]; final: Question; end?: { won: string; lost: string } };

/**
 * The questions for one unit's review, shuffled, with the hardest one saved for the final hit: a no-solution
 * question if the unit has one, otherwise the longest. Null for an unknown unit or one with too few questions.
 */
export function bossUnit(unit: string | null | undefined): BossUnit | null {
  if (!unit || !UNIT_TITLES[unit]) return null;
  const pool = bossPool().filter((q) => SKILL_UNIT(q.skill!) === unit);
  if (pool.length < MIN_POOL) return null;
  const special = pool.filter((q) => /no solution|infinitely many/i.test(q.text));
  const final = special[0] ?? [...pool].sort((a, b) => b.text.length - a.text.length)[0];
  return { unit, title: UNIT_TITLES[unit], questions: shuffle(pool.filter((q) => q !== final)), final, end: UNIT_END[unit] };
}

/** Units with a review ready today, for links from the course pages. */
export const bossUnits = () => Object.keys(UNIT_TITLES).filter((u) => bossUnit(u));
