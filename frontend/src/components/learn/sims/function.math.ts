import { fmt, isPoint, matchAll, MINUS, type When } from "./num.ts";

export const FUNCTION_MODES = ["run", "crack"] as const;
export type FunctionMode = (typeof FUNCTION_MODES)[number];
export type Rule = [number, number]; // multiply by, then add
export type FnState = { mode: FunctionMode; x: number; a: number; b: number; log: number[]; checked: boolean };
export const SECRET: Rule = [3, -4];

export const apply = ([a, b]: Rule, x: number) => a * x + b;

/** f(x) = 3x − 4, f(x) = −x, f(x) = 5 */
export function rule([a, b]: Rule): string {
  const ax = a === 0 ? "" : (a === 1 ? "" : a === -1 ? MINUS : fmt(a)) + "x";
  const bs = b === 0 ? (a === 0 ? "0" : "") : a === 0 ? fmt(b) : ` ${b < 0 ? MINUS : "+"} ${Math.abs(b)}`;
  return `f(x) = ${ax}${bs}`;
}

/** The rule the machine runs: the student's in run mode, the secret one in crack mode. */
export const machine = (s: FnState, secret: Rule): Rule => (s.mode === "crack" ? secret : [s.a, s.b]);

/** Feeding a number logs it once; the table keeps the last five. */
export const feed = (log: number[], x: number) => (log.includes(x) ? log : [...log, x].slice(-5));

export const cracked = (s: FnState, secret: Rule) => s.mode === "crack" && s.checked && s.a === secret[0] && s.b === secret[1];

/** What "Check my rule" says. */
export function verdict(s: FnState, secret: Rule): string {
  if (cracked(s, secret)) return `That's it. ${rule(secret)} works for every number.`;
  if (!s.log.length) return "Feed in a few numbers first, then check.";
  const bad = s.log.find((x) => apply([s.a, s.b], x) !== apply(secret, x));
  return bad === undefined
    ? "It fits so far. Feed in one more number to be sure."
    : `Not yet. Your rule turns ${fmt(bad)} into ${fmt(apply([s.a, s.b], bad))}, but the machine gave ${fmt(apply(secret, bad))}.`;
}

/** `f: [x, y]` means the machine turns x into y. */
export function fnTest(when: When, s: FnState, secret: Rule): boolean {
  if ("f" in when) {
    const p = when.f;
    if (!isPoint(p) || apply(machine(s, secret), p[0]) !== p[1]) return false;
  }
  return matchAll(when, { mode: s.mode, x: s.x, a: s.a, b: s.b, fed: s.log.length, cracked: cracked(s, secret) }, ["f"]);
}
