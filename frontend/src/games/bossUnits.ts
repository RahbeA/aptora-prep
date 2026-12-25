/**
 * Boss Level unit review: a Boss Level that only asks questions from one course-map unit's skills.
 * Open it at /app/games/boss-level?unit=<unit id>. The pool is every tagged question in the game banks whose skill
 * is in that unit, so it grows as items are added. A unit is offered only once its pool is big enough for a fight.
 */
import { BOSS_UNIT_QUESTIONS } from "./bossBank.ts";
import { BOAT_QUESTIONS, BOSS_FINAL, BOSS_QUESTIONS, KART_QUESTIONS, KART_SHORTCUTS, TOWER_QUESTIONS } from "./content.ts";
import { BEAT_ACE, shuffle, SPRINT } from "./quick.ts";
import { SKILL_UNIT } from "./skills.ts";
import type { Question } from "./types";

/** Course-map units Boss Level can review (unit_title from content/course-map/course-map.csv). */
const UNIT_TITLES: Record<string, string> = {
  "ACT-ENG-U01": "Topic Development",
  "ACT-ENG-U02": "Organization, Unity and Cohesion",
  "ACT-ENG-U03": "Knowledge of Language",
  "ACT-ENG-U04": "Usage and Sentence Structure",
  "ACT-MATH-U01": "Number and Quantity",
  "ACT-MATH-U02": "Advanced Functions and Algebra",
  "ACT-MATH-U03": "Trigonometry",
  "ACT-MATH-U04": "Advanced Geometry",
  "ACT-MATH-U05": "Counting and Probability",
  "ACT-MATH-U06": "Modeling and Multi-Step Problems",
  "ACT-READ-U01": "Relationships and Summaries",
  "ACT-READ-U02": "Point of View and Language",
  "ACT-READ-U03": "Arguments",
  "ACT-READ-U04": "Passage Types",
  "BOTH-ENG-U01": "Transitions",
  "BOTH-ENG-U02": "Sentence Boundaries",
  "BOTH-ENG-U03": "Punctuation Within Sentences",
  "BOTH-ENG-U04": "Agreement",
  "BOTH-ENG-U05": "Verb Forms",
  "BOTH-ENG-U06": "Modifiers, Plurals and Possessives",
  "BOTH-MATH-U01": "Linear equations",
  "BOTH-MATH-U02": "Lines and Linear Functions",
  "BOTH-MATH-U03": "Systems of Equations",
  "BOTH-MATH-U04": "Expressions, Exponents and Polynomials",
  "BOTH-MATH-U05": "Quadratics",
  "BOTH-MATH-U06": "Functions",
  "BOTH-MATH-U07": "Ratios, Rates and Percents",
  "BOTH-MATH-U08": "Statistics and Data",
  "BOTH-MATH-U09": "Probability",
  "BOTH-MATH-U10": "Geometry and Right Triangle Trigonometry",
  "BOTH-MATH-U11": "Circles",
  "BOTH-READ-U01": "Key Ideas and Details",
  "BOTH-READ-U02": "Craft and Structure",
  "BOTH-READ-U03": "Integration of Knowledge and Ideas",
};
/**
 * End-screen lines for units whose review isn't about minus signs. BOTH-MATH-U01 keeps the Sign Snatcher's own
 * lines (the default); a unit not listed here gets endFor(title).
 */
const UNIT_END: Record<string, { won: string; lost: string }> = {
  "BOTH-MATH-U04": {
    won: "Brackets, powers and factors all came out right.",
    lost: "Expressions are where the points went. Multiply every term inside the brackets, check the exponent rules, and come back.",
  },
};
const endFor = (title: string) => ({
  won: `You cleared the ${title} review. Every hit landed.`,
  lost: `${title} is where the points went. Go back over the unit's lessons and come back.`,
});
/** The Sign Snatcher's lines. Minus-sign taunts fit the linear equations fight; other unit reviews get neutral ones. */
const SIGN_TAUNTS = { last: "“One sign left. You’ll never find it.”", miss: "“I’ll take that minus, thanks.”", idle: "“Every sign you drop is mine.”" };
const REVIEW_TAUNTS = { last: "“One question left. You’ll never get it.”", miss: "“I’ll take that point, thanks.”", idle: "“Every slip you make is mine.”" };
/** The default fight and the linear equations review are about minus signs; other unit reviews aren't. */
export const signFight = (unit?: string) => !unit || unit === "BOTH-MATH-U01";
export const tauntsFor = (unit?: string) => (signFight(unit) ? SIGN_TAUNTS : REVIEW_TAUNTS);

/** Fewer distinct questions than this and the six hits would mostly be repeats. */
export const MIN_POOL = 6;

/** Without the game-specific fields, and phrased as a question: a bare equation gets "Solve" in front. */
const plain = ({ text, options, answer, why, skill }: Question): Question => ({ text: /^Solve |\?$/.test(text) ? text : `Solve ${text}`, options, answer, why, skill });
const key = (q: Question) => q.text.replace(/^Solve\s+/i, "").replace(/\s+/g, " ").trim();

/** Every tagged question from the game banks, one per equation, keeping the four-option version where there is one. */
export function bossPool(): Question[] {
  const all = [...BOSS_UNIT_QUESTIONS, ...BOSS_QUESTIONS, BOSS_FINAL, ...BOAT_QUESTIONS, ...TOWER_QUESTIONS, ...SPRINT.flat(), ...BEAT_ACE, ...KART_QUESTIONS, ...KART_SHORTCUTS];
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
  return { unit, title: UNIT_TITLES[unit], questions: shuffle(pool.filter((q) => q !== final)), final, end: UNIT_END[unit] ?? (unit === "BOTH-MATH-U01" ? undefined : endFor(UNIT_TITLES[unit])) };
}

/** Units with a review ready today, for links from the course pages. */
export const bossUnits = () => Object.keys(UNIT_TITLES).filter((u) => bossUnit(u));
