/**
 * Starter content for the four quick games. Every answer, wrong line and fix was checked by hand.
 * Game answers live in the browser, so games never draw keyed questions from the practice bank.
 */
import { GRAMMAR_PAIRS } from "./grammarBank.ts";
import { linearSkill, SKILL } from "./skills.ts";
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
  return { text, options, answer: i, why, skill: linearSkill(text) };
};

// ---------- A or B (grammar) ----------

/**
 * Two sentences, one punctuated correctly: pick it. The sentences are the in-house Comma Splice Sprint bank
 * (backend/learning/content/game_items.py SPLICES), copied word for word; skills.test.ts checks they still match.
 * Each pair puts one wrong sentence next to one right one, and reports the skill the wrong one breaks.
 * The other grammar skills mapped to A or B come as ready-made pairs (the same sentence fixed and broken) in
 * grammarBank.ts GRAMMAR_PAIRS.
 */
export const GRAMMAR_WRONG: [text: string, skill: string, why: string][] = [
  ["The library closes at nine, I usually leave by eight.", SKILL.splices, "Two sentences joined by only a comma."], // cs-01
  ["The data were clear, the hypothesis was wrong.", SKILL.splices, "Two sentences joined by only a comma."], // cs-04
  ["We missed the bus, however, the next one came quickly.", SKILL.conjunctiveAdverbs, "\"However\" isn't a conjunction, so this is still a splice."], // cs-06
  ["Bees communicate through dance, it tells others where food is.", SKILL.splices, "Two sentences joined by only a comma."], // cs-08
  ["She studied for an hour, then she took a short break.", SKILL.splices, "\"Then\" isn't a conjunction; this is a splice."], // cs-09
  ["Our team lost the first game, we won the next three.", SKILL.splices, "Two sentences joined by only a comma."], // cs-11
  ["The river flooded the valley, farmers moved their cattle uphill.", SKILL.splices, "Two sentences joined by only a comma."], // cs-14
  ["The test was long, it covered six chapters.", SKILL.splices, "Two sentences joined by only a comma."], // cs-16
  ["The coach blew the whistle, the players ran to the line.", SKILL.splices, "Two sentences joined by only a comma."], // cs-18
  ["The painting is old, it is still bright and clear.", SKILL.splices, "Two sentences joined by only a comma."], // cs-21
  ["Owls hunt at night, therefore they rely on hearing.", SKILL.conjunctiveAdverbs, "\"Therefore\" isn't a conjunction; this is a splice."], // cs-22
  ["I wanted to join the club, I didn't have time.", SKILL.splices, "Two sentences joined by only a comma."], // cs-24
];
export const GRAMMAR_RIGHT: string[] = [
  "The library closes at nine; I usually leave by eight.", // cs-02
  "Maya finished the essay, and she started on the bibliography.", // cs-03
  "Although it rained all morning, the game started on time.", // cs-05
  "The fossils, which were found in 1998, are millions of years old.", // cs-07
  "The museum reopened in May, and attendance doubled.", // cs-10
  "Because the road was icy, the buses ran late.", // cs-12
  "The recipe looked simple, but it took all afternoon.", // cs-13
  "My brother, who plays the cello, practices every night.", // cs-15
  "The storm passed quickly; the cleanup took weeks.", // cs-17
  "When the lights went out, everyone reached for a phone.", // cs-19
  "Tickets sold out in an hour, so the band added a second show.", // cs-20
  "The bridge, built in 1932, still carries heavy traffic.", // cs-23
];

/** Two options. `text` is the wrong sentence, so a miss lists it on the finish screen. */
export type Pair = Question & { ask: string };

/** Every correct sentence A or B can show: the splice fixes plus the bank's right versions (e2e bots pick by these). */
export const GRAMMAR_ANSWERS: string[] = [...GRAMMAR_RIGHT, ...GRAMMAR_PAIRS.map(([, , right]) => right)];

/** The words of a sentence, ignoring punctuation and case: two versions that differ only in punctuation match. */
const words = (s: string) => s.toLowerCase().replace(/[^a-z0-9' ]+/g, " ").split(/\s+/).filter(Boolean).join(" ");
/** Punctuation skills (BOTH-ENG-U02 and U03) other than fragments (U02-S01) and subordination (U02-S07). */
const PUNCTUATION = /^BOTH-ENG-U0(2-S0[2-6]|3-S\d\d)$/;

/**
 * "Punctuated correctly" only when the pair tests punctuation and the two sentences have the same words. Usage
 * skills, fragments, subordination and any pair whose versions differ in wording ask "written correctly".
 */
export const askFor = (skill: string, right: string, wrong: string) =>
  PUNCTUATION.test(skill) && words(right) === words(wrong) ? "Which sentence is punctuated correctly?" : "Which sentence is written correctly?";

const pair = (right: string, wrong: string, why: string, skill: string): Pair => {
  const first = Math.random() < 0.5;
  return { ask: askFor(skill, right, wrong), text: wrong, options: first ? [right, wrong] : [wrong, right], answer: first ? 0 : 1, why, skill };
};

/** A fresh deck: every wrong splice sentence beside a right one, plus every bank pair, shuffled, sides shuffled. */
export function grammarPairs(): Pair[] {
  const rights = shuffle(GRAMMAR_RIGHT);
  const splices = GRAMMAR_WRONG.map(([wrong, skill, why], i) => pair(rights[i % rights.length], wrong, why, skill));
  const bank = GRAMMAR_PAIRS.map(([, skill, right, wrong, why]) => pair(right, wrong, why, skill));
  return shuffle([...splices, ...bank]);
}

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
const round = (q: Question, aceAnswer: string, trap: TrapCode, work: WorkLine[]): AceRound => ({ ...q, ace: q.options.indexOf(aceAnswer), trap, work, skill: linearSkill(q.text, trap) });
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
export type Hunt = { work: WorkLine[]; trap: TrapCode; why: string; text: string; answer: string; skill: string };
const hunt = (trap: TrapCode, answer: string, why: string, work: WorkLine[]): Hunt => ({ work, trap, why, text: work[0].text, answer, skill: linearSkill(work[0].text, trap) });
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
