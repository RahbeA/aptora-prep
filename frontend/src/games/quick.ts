/**
 * Starter content for the four quick games. Every answer, wrong line and fix was checked by hand.
 * A or B and Speed Sprint also draw from the practice bank (see bank.ts). Beat Ace and Trap Hunter need worked
 * wrong steps, which bank questions don't carry yet, so they use these sets.
 */
import type { Question } from "./types";

/** Trap codes are the ones in TrapCode (sign_error, distribution_error, partial_division, wrong_quantity). */
export type TrapCode = "sign_error" | "distribution_error" | "partial_division" | "wrong_quantity";
export const QUICK_TRAPS: { code: TrapCode; name: string; desc: string; icon: "parentheses" | "minus" | "divide" | "crosshair" }[] = [
  { code: "distribution_error", name: "Distributed to only one term", desc: "Multiplied the first term and skipped the second", icon: "parentheses" },
  { code: "sign_error", name: "Lost a negative sign", desc: "Dropped a minus along the way", icon: "minus" },
  { code: "partial_division", name: "Divided only part of a side", desc: "Divided one term and left the rest", icon: "divide" },
  { code: "wrong_quantity", name: "Solved for the wrong thing", desc: "Found x when the question asked for something else", icon: "crosshair" },
];
export const trapName = (code: TrapCode) => QUICK_TRAPS.find((t) => t.code === code)?.name ?? "";

const mc = (text: string, options: string[], answer: string, why: string): Question => {
  const i = options.indexOf(answer);
  if (i < 0) throw new Error(`No answer ${answer} in ${text}`);
  return { text, options, answer: i, why };
};

// ---------- A or B ----------

/** Two options. `ask` is the small line over the big prompt. */
export type Pair = Question & { ask: string };
const pair = (ask: string, text: string, a: string, b: string, right: 0 | 1, why: string): Pair => ({ ask, text, options: [a, b], answer: right, why });
export const A_OR_B: Pair[] = [
  pair("Solve", "x + 7 = 3", "x = −4", "x = 4", 0, "Subtract 7 from both sides: 3 − 7 is −4."),
  pair("Solve", "3x = −12", "x = 4", "x = −4", 1, "−12 ÷ 3 is −4. The sign stays."),
  pair("This is the same as", "2(x + 5)", "2x + 5", "2x + 10", 1, "The 2 multiplies both terms: 2x and 10."),
  pair("Solve", "x − 6 = −2", "x = 4", "x = −8", 0, "Add 6 to both sides: −2 + 6 is 4."),
  pair("Solve", "−3x = 15", "x = −5", "x = 5", 0, "15 ÷ −3 is −5."),
  pair("This is the same as", "5x − 2x", "3", "3x", 1, "5 x’s minus 2 x’s leaves 3 x’s."),
  pair("Solve", "x/2 = 8", "x = 4", "x = 16", 1, "Multiply both sides by 2: x = 16."),
  pair("This is the same as", "−(x − 4)", "−x + 4", "−x − 4", 0, "The minus flips both signs: −x and +4."),
  pair("Solve", "10 = x + 12", "x = 2", "x = −2", 1, "Subtract 12 from both sides: 10 − 12 is −2."),
  pair("Solve", "4x + 4 = 0", "x = −1", "x = 0", 0, "4x = −4, so x = −1."),
  pair("This is the same as", "3(x − 2)", "3x − 6", "3x − 2", 0, "The 3 multiplies both terms: 3x and −6."),
  pair("Solve", "2x + 6 = 10", "x = 2", "x = 8", 0, "Subtract 6 first: 2x = 4, so x = 2."),
  pair("Solve", "−2x = −10", "x = −5", "x = 5", 1, "A negative divided by a negative is positive: x = 5."),
  pair("This is the same as", "6x ÷ 3", "2x", "3x", 0, "6 ÷ 3 is 2, so 2x."),
  pair("Solve", "x − 9 = −4", "x = 5", "x = −13", 0, "Add 9 to both sides: −4 + 9 is 5."),
  pair("Solve", "4(x + 1) = 20", "x = 4", "x = 19/4", 0, "4x + 4 = 20, so 4x = 16 and x = 4."),
];

// ---------- Speed sprint ----------

export const LEVELS = ["Easy", "Medium", "Hard", "Expert"] as const;
/** One pool per level. Bank questions join the pool that matches their difficulty. */
export const SPRINT: Question[][] = [
  [
    mc("x + 5 = 12", ["5", "7", "17", "−7"], "7", "12 − 5 is 7."),
    mc("x − 4 = 9", ["5", "−13", "13", "36"], "13", "Add 4 to both sides: 9 + 4 is 13."),
    mc("3x = 18", ["15", "6", "21", "54"], "6", "18 ÷ 3 is 6."),
    mc("x/3 = 5", ["5/3", "8", "2", "15"], "15", "Multiply both sides by 3: x = 15."),
  ],
  [
    mc("2x + 3 = 11", ["7", "4", "5.5", "16"], "4", "Subtract 3: 2x = 8, so x = 4."),
    mc("5x − 7 = 18", ["2.2", "11", "5", "25"], "5", "Add 7: 5x = 25, so x = 5."),
    mc("3x + 4 = −8", ["4", "−4/3", "−12", "−4"], "−4", "Subtract 4: 3x = −12, so x = −4."),
    mc("8 − x = 3", ["−5", "5", "11", "−11"], "5", "8 − 5 is 3, so x = 5."),
  ],
  [
    mc("3(x − 2) = 12", ["14/3", "2", "6", "10"], "6", "3x − 6 = 12, so 3x = 18 and x = 6."),
    mc("7x + 4 = 3x − 12", ["−4", "−2", "2", "4"], "−4", "4x = −16, so x = −4."),
    mc("2(x + 4) = 18", ["7", "5", "9", "11"], "5", "2x + 8 = 18, so 2x = 10 and x = 5."),
    mc("6 − 2x = 14", ["−10", "4", "−4", "10"], "−4", "−2x = 8, and 8 ÷ −2 is −4."),
  ],
  [
    mc("5(x − 2) = 3x + 6", ["−2", "4", "16", "8"], "8", "5x − 10 = 3x + 6, so 2x = 16 and x = 8."),
    mc("4(2x − 1) = 3x + 11", ["3", "1.4", "2.4", "5"], "3", "8x − 4 = 3x + 11, so 5x = 15 and x = 3."),
    mc("0.5x + 3 = 2x − 6", ["2", "6", "4.5", "9"], "6", "Move the x terms: 9 = 1.5x, so x = 6."),
    mc("9x − 4 = 5x + 12", ["4", "2", "3", "8"], "4", "4x = 16, so x = 4."),
  ],
];

// ---------- Beat Ace and Trap Hunter ----------

/** A line of wrong work. `fix` is what the line should say; empty when the line is fine. */
export type WorkLine = { text: string; fix: string };
const w = (...lines: (string | [string, string])[]): WorkLine[] => lines.map((l) => (typeof l === "string" ? { text: l, fix: "" } : { text: l[0], fix: l[1] }));

/** Ace's answer is `options[ace]`, the trap he fell for is `trap`. */
export type AceRound = Question & { ace: number; trap: TrapCode; work: WorkLine[] };
const round = (q: Question, aceAnswer: string, trap: TrapCode, work: WorkLine[]): AceRound => ({ ...q, ace: q.options.indexOf(aceAnswer), trap, work });
export const BEAT_ACE: AceRound[] = [
  round(mc("7x + 4 = 3x − 12", ["−4", "−2", "2", "4"], "−4", "Subtracting 4 from −12 gives −16, not 16. Dividing −16 by 4 gives −4."), "4", "sign_error",
    w("7x + 4 = 3x − 12", "4x + 4 = −12", ["4x = 16", "4x = −16"], ["x = 4", "x = −4"])),
  round(mc("2(x + 4) = 18", ["5", "7", "9", "11"], "5", "The 2 multiplies both terms, so 2(x + 4) is 2x + 8. Then 2x = 10 and x = 5."), "7", "distribution_error",
    w("2(x + 4) = 18", ["2x + 4 = 18", "2x + 8 = 18"], ["2x = 14", "2x = 10"], ["x = 7", "x = 5"])),
  round(mc("3x + 6 = 15", ["−1", "3", "7", "9"], "3", "Dividing by 3 means every term gets divided: x + 2 = 5, so x = 3."), "−1", "partial_division",
    w("3x + 6 = 15", ["x + 6 = 5", "x + 2 = 5"], ["x = −1", "x = 3"])),
  round(mc("If 2x − 9 = 7, what is x − 4?", ["4", "8", "12", "16"], "4", "x is 8, but the question asks for x − 4. That is 4."), "8", "wrong_quantity",
    w("2x − 9 = 7", "2x = 16", ["x = 8", "x − 4 = 4"])),
  round(mc("6 − 2x = 14", ["−10", "−4", "4", "10"], "−4", "−2x = 8, and 8 ÷ −2 is −4."), "4", "sign_error",
    w("6 − 2x = 14", "−2x = 8", ["x = 4", "x = −4"])),
];

/** A piece of wrong work. The line with a `fix` is the bad one. */
export type Hunt = { work: WorkLine[]; trap: TrapCode; why: string; text: string; answer: string };
const hunt = (trap: TrapCode, answer: string, why: string, work: WorkLine[]): Hunt => ({ work, trap, why, text: work[0].text, answer });
export const TRAP_HUNT: Hunt[] = [
  hunt("distribution_error", "x = 3", "The 3 multiplies both terms, so 3(x + 4) is 3x + 12. Then 3x = 9 and x = 3.",
    w("3(x + 4) = 21", ["3x + 4 = 21", "The 4 should be 12"], "3x = 17", "x = 17/3")),
  hunt("sign_error", "x = −5", "−3x = 15, and 15 ÷ −3 is −5.",
    w("5 − 3x = 20", "−3x = 15", ["x = 5", "15 ÷ −3 is −5"])),
  hunt("partial_division", "x = 3", "Divide every term by 4: x + 2 = 5, so x = 3.",
    w("4x + 8 = 20", ["x + 8 = 5", "The 8 should be divided too: x + 2 = 5"], "x = −3")),
  hunt("wrong_quantity", "3x = 12", "3x = 12 already answers it. Dividing by 3 found x instead.",
    w("If 3x + 1 = 13, what is 3x?", "3x = 12", ["x = 4", "The question asks for 3x, which is 12"])),
  hunt("distribution_error", "x = 5", "4(x − 3) is 4x − 12. Then 4x = 20 and x = 5.",
    w("4(x − 3) = 8", ["4x − 3 = 8", "The 3 should be 12"], "4x = 11", "x = 11/4")),
  hunt("sign_error", "x = −7", "Subtract 9 from both sides: 2 − 9 is −7.",
    w("x + 9 = 2", ["x = 11", "2 − 9 is −7"])),
  hunt("partial_division", "x = 8", "Divide every term by 2: x − 3 = 5, so x = 8.",
    w("2x − 6 = 10", ["x − 6 = 5", "The 6 should be divided too: x − 3 = 5"], "x = 11")),
  hunt("wrong_quantity", "x + 1 = 5", "x = 4, so x + 1 = 5.",
    w("If 5x − 2 = 18, what is x + 1?", "5x = 20", ["x = 4", "The question asks for x + 1, which is 5"])),
];

/** Fisher–Yates on a copy. */
export function shuffle<T>(list: readonly T[]): T[] {
  const out = [...list];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/** A prompt as a sentence: adds a period unless it already ends with one, or with a question mark. */
export const sentence = (s: string) => (/[.?!]$/.test(s) ? s : `${s}.`);
