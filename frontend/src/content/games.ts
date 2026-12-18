/** Round logic for games. Item banks live on the server (editable in the admin console); Percent Blitz and Cancel Out are generated. */
import { bankSkill, SKILL } from "../games/skills.ts";

/** `skill` is the course-map skill the item tests, reported to the knowledge model (games/skills.ts). */
export type GameItem = { text: string; options: string[]; answer: number; why: string; skill?: string };
export type GameDef = { rules: string[]; skillLine: string; generate?: () => GameItem; binary?: boolean };

const shuffle = <T,>(a: T[]) => {
  const b = [...a];
  for (let i = b.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [b[i], b[j]] = [b[j], b[i]];
  }
  return b;
};
const pick = <T,>(a: T[]) => a[Math.floor(Math.random() * a.length)];

/** Cycle through a bank in random order without repeats until it runs out. */
function deck<T>(items: T[], make: (t: T) => GameItem) {
  let queue: T[] = [];
  return () => {
    if (!queue.length) queue = shuffle(items);
    return make(queue.pop()!);
  };
}

/** Put the correct option among the distractors in a random position. */
function choices(correct: string, wrong: string[], why: string, text: string): GameItem {
  const options = shuffle([correct, ...wrong]);
  return { text, options, answer: options.indexOf(correct), why };
}

/** A bank item from the server (edited in the admin console). Binary items have `ok`; the others `answer` + `wrong`. */
export type BankItem = { key: string; text: string; why: string; ok?: boolean; answer?: string; wrong?: string[] };

const fromBank = (slug: string, it: BankItem, binary?: boolean): GameItem => ({
  ...(binary ? { text: it.text, options: ["Correct", "Comma splice"], answer: it.ok ? 0 : 1, why: it.why } : choices(it.answer ?? "", it.wrong ?? [], it.why, it.text)),
  skill: bankSkill(slug, it.key),
});

/** Next-item function for a game: from its server bank, or generated for Percent Blitz and Cancel Out. */
export function makeNext(slug: string, bank: BankItem[]): () => GameItem {
  const def = GAME_DEFS[slug];
  if (def.generate) return def.generate;
  const next = deck(bank, (it) => fromBank(slug, it, def.binary));
  return bank.length ? next : () => ({ text: "This game has no items yet.", options: ["OK"], answer: 0, why: "" });
}

// ---- Percent Blitz (generated) ----
/** Percent change items test percent change; the rest test percents. */
function percentItem(): GameItem {
  const kind = pick(["of", "off", "back", "change"]);
  return { ...percentBase(kind), skill: kind === "change" ? SKILL.percentChange : SKILL.percents };
}
function percentBase(kind: string): GameItem {
  if (kind === "of") {
    const p = pick([10, 15, 20, 25, 30, 40, 50, 75]);
    const base = pick([20, 40, 60, 80, 120, 160, 200]);
    const v = (p * base) / 100;
    return choices(fmt(v), uniq([fmt(base - v), fmt(v * 2), fmt(p + base / 10)], fmt(v)), `${p}% of ${base} is ${p / 100} × ${base} = ${fmt(v)}.`, `What is ${p}% of ${base}?`);
  }
  if (kind === "off") {
    const p = pick([10, 20, 25, 30, 40, 50]);
    const base = pick([40, 60, 80, 120, 150, 200]);
    const v = base * (1 - p / 100);
    return choices(`$${fmt(v)}`, uniq([`$${fmt(base * p / 100)}`, `$${fmt(base - p)}`, `$${fmt(base * (1 + p / 100))}`], `$${fmt(v)}`), `${p}% off leaves ${100 - p}%: ${base} × ${(100 - p) / 100} = ${fmt(v)}.`, `$${base} with ${p}% off costs:`);
  }
  if (kind === "back") {
    const p = pick([20, 25, 50]);
    const orig = pick([40, 60, 80, 120, 200]);
    const now = orig * (1 - p / 100);
    return choices(`$${fmt(orig)}`, uniq([`$${fmt(now * (1 + p / 100))}`, `$${fmt(now + p)}`, `$${fmt(now * (1 - p / 100))}`], `$${fmt(orig)}`), `${fmt(now)} is ${100 - p}% of the original, so ${fmt(now)} ÷ ${(100 - p) / 100} = ${fmt(orig)}.`, `After ${p}% off, it costs $${fmt(now)}. Original price?`);
  }
  const a = pick([20, 40, 50, 80, 100, 200]);
  const p = pick([10, 25, 50, 100]);
  const up = Math.random() < 0.6;
  const b = up ? a * (1 + p / 100) : a * (1 - Math.min(p, 50) / 100);
  const real = Math.round((Math.abs(b - a) / a) * 100);
  const wrong = Math.round((Math.abs(b - a) / b) * 100);
  return choices(`${real}% ${up ? "increase" : "decrease"}`, uniq([`${wrong}% ${up ? "increase" : "decrease"}`, `${real}% ${up ? "decrease" : "increase"}`, `${fmt(Math.abs(b - a))}% ${up ? "increase" : "decrease"}`], `${real}% ${up ? "increase" : "decrease"}`),
    `Change ÷ original = ${fmt(Math.abs(b - a))} ÷ ${a} = ${real}%.`, `${a} → ${fmt(b)} is a:`);
}
const fmt = (n: number) => (Number.isInteger(n) ? String(n) : n.toFixed(2).replace(/0$/, ""));
function uniq(list: string[], correct: string) {
  return [...new Set(list.filter((x) => x !== correct))].slice(0, 3);
}

// ---- Cancel Out (generated) ----
function term(c: number, v: string, first = false) {
  const abs = Math.abs(c) === 1 ? "" : String(Math.abs(c));
  if (first) return `${c < 0 ? "−" : ""}${abs}${v}`;
  return ` ${c < 0 ? "−" : "+"} ${abs}${v}`;
}
function cancelItem(): GameItem {
  const k = pick([2, 3, 4, 5, -2, -3, -4]);
  const b2 = pick([1, -1, 2, -2]);
  const b1 = -k * b2;
  const a1 = pick([1, 2, 3, 4, 5]);
  const a2 = pick([1, 2, 3, 5]);
  const x = pick([1, 2, 3, -1]), y = pick([1, 2, -2, 4]);
  const c1 = a1 * x + b1 * y, c2 = a2 * x + b2 * y;
  const eq = (a: number, b: number, c: number) => `${term(a, "x", true)}${term(b, "y")} = ${c < 0 ? "−" : ""}${Math.abs(c)}`;
  const text = `${eq(a1, b1, c1)}\n${eq(a2, b2, c2)}\nMultiply the second equation by what so y cancels when you add?`;
  const correct = `× ${k < 0 ? "−" : ""}${Math.abs(k)}`;
  const wrongs = [-k, Math.abs(b1) === Math.abs(k) ? k + (k > 0 ? 1 : -1) : Math.abs(b1), k * 2].map((v) => `× ${v < 0 ? "−" : ""}${Math.abs(v)}`);
  return { ...choices(correct, uniq(wrongs, correct), `Then the y terms are ${b1}y and ${k * b2}y, which add to 0.`, text), skill: SKILL.systems };
}

export const GAME_DEFS: Record<string, GameDef> = {
  "comma-splice-sprint": {
    binary: true,
    rules: ["A sentence appears. Decide if it's punctuated correctly or if it's a comma splice.", "Each correct answer is 100 points. Streaks multiply your score up to ×4.", "You have 60 seconds. Use ← and → keys, or tap."],
    skillLine: "Skill: Boundaries · SAT Reading and Writing, ACT English",
  },
  "transition-match": {
    rules: ["Two sentences appear with a blank between them.", "Pick the transition that fits. Each correct answer is 100 points; streaks multiply up to ×4.", "You have 60 seconds. Use keys 1–3, or tap."],
    skillLine: "Skill: Transitions · SAT Reading and Writing",
  },
  "context-clues": {
    rules: ["A sentence appears with a missing word.", "Use the clue in the sentence to pick the word. Streaks multiply your score up to ×4.", "You have 60 seconds. Use keys 1–3, or tap."],
    skillLine: "Skill: Words in context · SAT Reading and Writing",
  },
  "percent-blitz": {
    rules: ["Percent questions, no calculator.", "Each correct answer is 100 points; streaks multiply up to ×4.", "You have 60 seconds. Use keys 1–4, or tap."],
    skillLine: "Skill: Percentages · SAT Math",
    generate: percentItem,
  },
  "cancel-out": {
    rules: ["Two equations appear.", "Pick the number to multiply the second equation by so that y cancels when you add them.", "You have 60 seconds. Use keys 1–4, or tap."],
    skillLine: "Skill: Systems of two linear equations · SAT Math",
    generate: cancelItem,
  },
};
