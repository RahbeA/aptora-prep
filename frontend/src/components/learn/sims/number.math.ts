import { clamp, fmt, matchAll, MINUS, type When } from "./num.ts";

export const NUMBER_MODES = ["add", "inequality", "absolute"] as const;
export type NumberMode = (typeof NUMBER_MODES)[number];
export const OPS = ["<", "<=", ">", ">="] as const;
export type Op = (typeof OPS)[number];
export const OP_SHOW: Record<Op, string> = { "<": "<", "<=": "≤", ">": ">", ">=": "≥" };
export const OP_WORDS: Record<Op, string> = { "<": "less than", "<=": "less than or equal to", ">": "greater than", ">=": "greater than or equal to" };

export type NumberState = { mode: NumberMode; start: number; move: number; op: Op; edge: number; test: number; center: number; distance: number };
export const NUMBER_START: NumberState = { mode: "add", start: 0, move: 4, op: ">", edge: 1, test: 4, center: 0, distance: 2 };

/** The move can't run off the line: the arrow always lands between −10 and 10. */
export const fitMove = (start: number, move: number) => clamp(move, -10 - start, 10 - start);

export function holds(op: Op, x: number, k: number): boolean {
  return op === "<" ? x < k : op === "<=" ? x <= k : op === ">" ? x > k : x >= k;
}

export function numberReport(s: NumberState) {
  const move = fitMove(s.start, s.move);
  return { mode: s.mode, start: s.start, move, end: s.start + move, op: s.op, edge: s.edge, test: s.test, test_in: holds(s.op, s.test, s.edge), center: s.center, distance: s.distance };
}

export const numberTest = (when: When, s: NumberState) => matchAll(when, numberReport(s));

/** The equation and a plain note under it. */
export function sentence(s: NumberState): { eq: string; note: string } {
  const r = numberReport(s);
  if (s.mode === "add") {
    const b = r.move;
    return {
      eq: `${fmt(s.start)} + ${b < 0 ? `(${fmt(b)})` : fmt(b)} = ${fmt(r.end)}`,
      note: b === 0 ? "No move yet" : `Same as ${fmt(s.start)} ${MINUS} ${b < 0 ? fmt(-b) : `(${fmt(-b)})`}`,
    };
  }
  if (s.mode === "inequality") {
    return {
      eq: `x ${OP_SHOW[s.op]} ${fmt(s.edge)}`,
      note: `Is ${fmt(s.test)} in? ${r.test_in ? "Yes" : "No"}, ${fmt(s.test)} is ${r.test_in ? "" : "not "}${OP_WORDS[s.op]} ${fmt(s.edge)}`,
    };
  }
  const inner = s.center === 0 ? "x" : `x ${s.center > 0 ? MINUS : "+"} ${Math.abs(s.center)}`;
  return {
    eq: `|${inner}| = ${s.distance}`,
    note: s.distance ? `x = ${fmt(s.center - s.distance)} or x = ${fmt(s.center + s.distance)}` : `Only x = ${fmt(s.center)}`,
  };
}
