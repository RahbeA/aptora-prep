import { matchAll, type When } from "./num.ts";

/** Tiles: two clauses (A, B), a joining word that makes a clause lean on another (S, e.g. "after"),
 *  a conjunction (c, e.g. "so"), and punctuation. */
export const TOKENS = ["A", "B", "S", "c", ",", ";", "."] as const;
export type Token = (typeof TOKENS)[number];
export type Words = { clauses: [string, string]; joiner: string; conjunction: string };
export const WORDS: Words = { clauses: ["the rain stopped", "we finished the game"], joiner: "after", conjunction: "so" };

export type Verdict = "empty" | "complete" | "comma_splice" | "run_on" | "almost" | "fragment" | "building";
export type Pattern = "simple" | "dependent_first" | "dependent_last" | "semicolon" | "comma_conjunction" | "two_sentences" | "";
export type Reading = { verdict: Verdict; pattern: Pattern; head: string; text: string };

/** The tiles as a shape: both clauses read as I. */
export const shape = (tiles: Token[]) => tiles.map((x) => (x === "A" || x === "B" ? "I" : x)).join("");

const PATTERNS: [RegExp, Pattern][] = [
  [/^I\.?$/, "simple"], [/^SI,I\.?$/, "dependent_first"], [/^ISI\.?$/, "dependent_last"],
  [/^I;I\.?$/, "semicolon"], [/^I,cI\.?$/, "comma_conjunction"], [/^I\.I\.?$/, "two_sentences"],
];

/** What the student has built so far, said plainly. */
export function read(tiles: Token[], w: Words = WORDS): Reading {
  const s = shape(tiles);
  const J = `“${w.joiner}”`, K = `“${w.conjunction}”`;
  if (!s) return { verdict: "empty", pattern: "", head: "Nothing here yet", text: `Start with a clause, or with ${J}.` };
  const p = PATTERNS.find(([re]) => re.test(s))?.[1];
  if (p) {
    const text = {
      simple: "It has a subject and a verb, and it stands on its own.",
      dependent_first: `“${cap(w.joiner)}” makes the first part lean on the second, and the comma separates them.`,
      dependent_last: `The ${J} part comes second, so no comma is needed.`,
      semicolon: "A semicolon can join two complete sentences.",
      comma_conjunction: `A comma plus ${K} can join two complete sentences.`,
      two_sentences: "Two complete sentences with a period between them.",
    }[p];
    return { verdict: "complete", pattern: p, head: "Complete sentence", text };
  }
  if (/^I,I\.?$/.test(s)) return { verdict: "comma_splice", pattern: "", head: "Comma splice", text: `Both parts are complete sentences. A comma alone can't join them. Try a semicolon, or add ${K}.` };
  if (/^II\.?$/.test(s)) return { verdict: "run_on", pattern: "", head: "Run-on", text: "Two complete sentences with nothing between them." };
  if (/^IcI\.?$/.test(s)) return { verdict: "almost", pattern: "", head: "Almost", text: `Put a comma before ${K}.` };
  if (/^SII\.?$/.test(s)) return { verdict: "almost", pattern: "", head: "Almost", text: `Put a comma after the ${J} part.` };
  if (/^(SI,?|S|cI|c)\.?$/.test(s)) {
    return { verdict: "fragment", pattern: "", head: "Fragment",
      text: s[0] === "S" ? `${cap(w.joiner)} leaves the reader waiting. ${cap(w.joiner)} ${w.clauses[0]}, what happened?` : "It can't stand on its own yet." };
  }
  return { verdict: "building", pattern: "", head: "Keep building", text: "These pieces don't fit together yet. Move a tile or remove one." };
}

export const cap = (t: string) => (t ? t[0].toUpperCase() + t.slice(1) : t);

/** The sentence as it reads, capitalised at the start and after a period. */
export function words(tiles: Token[], w: Words = WORDS): string[] {
  const text = (x: Token) => (x === "A" ? w.clauses[0] : x === "B" ? w.clauses[1] : x === "S" ? w.joiner : x === "c" ? w.conjunction : x);
  return tiles.map((x, i) => (i === 0 || tiles[i - 1] === "." ? cap(text(x)) : text(x)));
}

/** Clauses and joining words are used once; punctuation can repeat. */
export const usedUp = (tiles: Token[], x: Token) => /[ABSc]/.test(x) && tiles.includes(x);

export function swap(tiles: Token[], i: number, d: number): Token[] {
  const j = i + d;
  if (j < 0 || j >= tiles.length) return tiles;
  const t = tiles.slice();
  [t[i], t[j]] = [t[j], t[i]];
  return t;
}

export const sentenceTest = (when: When, tiles: Token[]) => {
  const r = read(tiles);
  return matchAll(when, { verdict: r.verdict, pattern: r.pattern });
};
