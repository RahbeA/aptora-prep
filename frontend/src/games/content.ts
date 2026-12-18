/**
 * Starter questions, the same ones as on the design canvas. Every answer and every trap option was checked by hand.
 * Swap these for a server bank when you have one; the README says which fields the backend is missing.
 */
import { linearSkill, SKILL } from "./skills.ts";
import type { Question, Trap, TrapQuestion } from "./types";

/** Every item here is a linear equation, tagged by linearSkill (skills.ts). */
const q = (text: string, options: string[], answer: number, why: string): Question => ({ text, options, answer, why, skill: linearSkill(text) });

/** Three traps, three enemies. `name` is the mistake in words, and what the student picks for a critical hit. */
export const TRAPS: { who: string; sprite: "flip" | "halfsy" | "wobble"; does: string; name: string }[] = [
  { who: "Flip", sprite: "flip", does: "Drops minus signs when nobody’s looking", name: "Lost a negative sign" },
  { who: "Halfsy", sprite: "halfsy", does: "Multiplies the first term and skips the second", name: "Distributed to only one term" },
  { who: "Wobble", sprite: "wobble", does: "Divides part of a side and leaves the rest", name: "Divided only part of a side" },
];

/** Halfsy (trap 1) is the distribution trap, so those items test distributing. */
const t = (trap: Trap, trapOption: number, base: Question): TrapQuestion => ({ ...base, trap, trapOption, skill: trap === 1 ? SKILL.distribute : base.skill });
export const TOWER_QUESTIONS: TrapQuestion[] = [
  t(0, 3, q("7x + 4 = 3x − 12", ["−4", "−2", "2", "4"], 0, "4x = −16, so x is −4. The 16 is negative.")),
  t(0, 2, q("6 − 2x = 14", ["−10", "−4", "4", "10"], 1, "−2x = 8, and 8 ÷ −2 is −4.")),
  t(0, 0, q("−3(x − 1) = 12", ["−5", "−3", "3", "5"], 1, "−3 times −1 is +3. So −3x + 3 = 12, and x = −3.")),
  t(1, 1, q("2(x + 4) = 18", ["5", "7", "9", "11"], 0, "The 2 multiplies both terms: 2x + 8 = 18, so x = 5.")),
  t(1, 1, q("5(x − 2) = 15", ["1", "3.4", "5", "13"], 2, "The 5 multiplies both terms: 5x − 10 = 15, so x = 5.")),
  t(1, 1, q("3(x + 5) = 27", ["4", "7⅓", "14", "22"], 0, "The 3 multiplies both terms: 3x + 15 = 27, so x = 4.")),
  t(2, 0, q("3x + 6 = 15", ["−1", "3", "7", "9"], 1, "Subtract 6 first: 3x = 9, so x = 3. Dividing first means the 6 has to be divided too.")),
  t(2, 2, q("4x − 8 = 12", ["1", "5", "11", "20"], 1, "Add 8 first: 4x = 20, so x = 5. Dividing first means the 8 has to be divided too.")),
  t(2, 0, q("2x + 10 = 4", ["−8", "−3", "3", "7"], 1, "Subtract 10 first: 2x = −6, so x = −3. Dividing first means the 10 has to be divided too.")),
];

/** Ten gates, three lanes each, in order. */
export const KART_QUESTIONS: Question[] = [
  q("x + 7 = 3", ["−4", "4", "10"], 0, "3 − 7 is −4."),
  q("3x − 5 = 10", ["3", "5", "15"], 1, "Add 5 to both sides: 3x = 15, so x = 5."),
  q("2(x + 4) = 18", ["5", "7", "9"], 0, "The 2 multiplies both terms: 2x + 8 = 18, so x = 5."),
  q("6 − 2x = 14", ["4", "10", "−4"], 2, "Subtract 6: −2x = 8. Divide by −2: x = −4."),
  q("x/4 + 1 = 3", ["1", "8", "16"], 1, "x/4 = 2, so x = 8."),
  q("9x − 4 = 5x + 12", ["2", "4", "8"], 1, "4x = 16, so x = 4."),
  q("5(x − 2) = 3x + 6", ["−2", "4", "8"], 2, "5x − 10 = 3x + 6, so 2x = 16 and x = 8."),
  q("7x + 4 = 3x − 12", ["−4", "−2", "4"], 0, "4x = −16, so x = −4. The 16 is negative."),
  q("8 − x = 3x", ["2", "4", "−4"], 0, "Add x to both sides: 8 = 4x, so x = 2."),
  q("4x + 4 = 0", ["1", "0", "−1"], 2, "4x = −4, so x = −1."),
];
/** Harder ones for the two shortcuts. */
export const KART_SHORTCUTS: Question[] = [
  q("4(2x − 1) = 3x + 11", ["2.4", "3", "5"], 1, "8x − 4 = 3x + 11, so 5x = 15 and x = 3."),
  q("0.5x + 3 = 2x − 6", ["2", "6", "9"], 1, "Move the x terms: 9 = 1.5x, so x = 6."),
];

export const BOAT_QUESTIONS: Question[] = [
  q("x + 7 = 3", ["−10", "−4", "4", "10"], 1, "3 − 7 is −4."),
  q("3x − 5 = 10", ["5/3", "3", "5", "15"], 2, "3x = 15, so x = 5."),
  q("2(x + 4) = 18", ["5", "7", "9", "11"], 0, "2x + 8 = 18, so x = 5."),
  q("6 − 2x = 14", ["−10", "−4", "4", "10"], 1, "−2x = 8, so x = −4."),
  q("7x + 4 = 3x − 12", ["−4", "−2", "2", "4"], 0, "4x = −16, so x = −4."),
  q("x/4 + 1 = 3", ["1", "8", "12", "16"], 1, "x/4 = 2, so x = 8."),
  q("9x − 4 = 5x + 12", ["2", "3", "4", "8"], 2, "4x = 16, so x = 4."),
  q("5(x − 2) = 3x + 6", ["−2", "4", "8", "16"], 2, "2x = 16, so x = 8."),
  q("4(2x − 1) = 3x + 11", ["1.4", "2.4", "3", "5"], 2, "5x = 15, so x = 3."),
  q("0.5x + 3 = 2x − 6", ["2", "4.5", "6", "9"], 2, "9 = 1.5x, so x = 6."),
];

/** Cycles until the boss has one hit left, then the final question. */
export const BOSS_QUESTIONS: Question[] = [
  q("Solve x + 7 = 3", ["−10", "−4", "4", "10"], 1, "3 − 7 is −4, not 4."),
  q("Solve 6 − 2x = 14", ["−10", "−4", "4", "10"], 1, "−2x = 8, and 8 ÷ −2 is −4."),
  q("Solve 4x + 4 = −12", ["−4", "−2", "2", "4"], 0, "4x = −16, so x = −4."),
  q("Solve −3(x − 1) = 12", ["−5", "−3", "3", "5"], 1, "−3 times −1 is +3. So −3x = 9, and x = −3."),
  q("Solve 5(x − 2) = 3x + 6", ["−2", "4", "8", "16"], 2, "5x − 10 = 3x + 6, so 2x = 16 and x = 8."),
  q("Solve 7x + 4 = 3x − 12", ["−4", "−2", "2", "4"], 0, "4x = −16, so x = −4."),
];
export const BOSS_FINAL: Question = q("For what value of k does 2(kx − 3) = 8x + 5 have no solution?", ["2", "4", "8", "16"], 1, "No solution means the x terms match and the rest doesn’t: 2k = 8, so k = 4.");

/** Practice racers. Always label them as practice racers, never as other students. */
export const RACERS = [
  { name: "Riley", letter: "R", color: "#c2410c", face: "face-riley" },
  { name: "Nova", letter: "N", color: "#0b7a70", face: "face-nova" },
  { name: "Dex", letter: "D", color: "#6a3fd8", face: "face-dex" },
] as const;
