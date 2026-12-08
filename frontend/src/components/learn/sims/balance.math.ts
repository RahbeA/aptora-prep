import { gcd, matchAll, MINUS, type When } from "./num.ts";

/** One side of the scale: x boxes and ones (negative ones are balloons). */
export type Side = [number, number];
export type Problem = { left: Side; right: Side };
/** [left boxes, left ones, right boxes, right ones] */
export type Pans = [number, number, number, number];
export type Step = [string, string];

export const PROBLEMS: Problem[] = [
  { left: [1, 3], right: [0, 7] },
  { left: [3, 2], right: [1, 8] },
  { left: [2, -3], right: [0, 5] },
];

export const pansOf = (p: Problem): Pans => [p.left[0], p.left[1], p.right[0], p.right[1]];
/** The value of x that balances the problem. */
export const solution = (p: Problem) => (p.right[1] - p.left[1]) / (p.left[0] - p.right[0]);

export function side(a: number, n: number): string {
  const xs = a ? (a === 1 ? "" : String(a)) + "x" : "";
  if (!n) return a ? xs : "0";
  return xs + (a ? (n < 0 ? ` ${MINUS} ` : " + ") : n < 0 ? MINUS : "") + Math.abs(n);
}
export const equation = (v: Pans) => `${side(v[0], v[1])} = ${side(v[2], v[3])}`;

/** Left pan minus right pan, at the true x. Zero means level. */
export const tilt = (v: Pans, x: number) => (v[0] - v[2]) * x + v[1] - v[3];

/** `which`: 0 both sides, 1 left only, 2 right only. Limits keep the picture drawable. */
export function canApply(v: Pans, which: number, dx: number, dn: number): boolean {
  return [0, 1].every((k) => (which && which - 1 !== k) || (v[k * 2] + dx >= 0 && v[k * 2] + dx <= 6 && Math.abs(v[k * 2 + 1] + dn) <= 12));
}

/** Do the same thing to one or both sides, and log it if the scale stays level. Repeated
 *  "Take away 1" steps merge into one line ("Take away 3"). */
export function apply(v: Pans, log: Step[], which: number, dx: number, dn: number, x: number): { v: Pans; log: Step[] } {
  const n = v.slice() as Pans;
  [0, 1].forEach((k) => { if (!which || which - 1 === k) { n[k * 2] += dx; n[k * 2 + 1] += dn; } });
  const verb = dx + dn < 0 ? "Take away" : "Add";
  const out = log.slice();
  if (tilt(n, x) === 0) {
    const last = out[out.length - 1];
    const m = last?.[1].match(/^(Take away|Add) (\d+)$/);
    if (dn && m && m[1] === verb) out[out.length - 1] = [equation(n), `${verb} ${Number(m[2]) + 1}`];
    else out.push([equation(n), `${verb} ${dx ? "x" : "1"}`]);
  }
  return { v: n, log: out.slice(-5) };
}

/** Divide both sides by their common factor, when the scale is level. */
export const divisor = (v: Pans) => v.reduce((a, b) => gcd(a, Math.abs(b)), 0);
export function divide(v: Pans, log: Step[]): { v: Pans; log: Step[] } {
  const g = divisor(v);
  const n = v.map((k) => k / g) as Pans;
  return { v: n, log: [...log, [equation(n), `Divide by ${g}`] as Step].slice(-5) };
}

export function balanceReport(v: Pans, x: number, problem: number) {
  const level = tilt(v, x) === 0;
  const [lx, ln, rx, rn] = v;
  return {
    problem,
    isolated: level && ((lx > 0 && !ln && !rx) || (rx > 0 && !rn && !lx)),
    solved: level && ((lx === 1 && !ln && !rx) || (rx === 1 && !rn && !lx)),
  };
}

export const balanceTest = (when: When, v: Pans, x: number, problem: number) => matchAll(when, balanceReport(v, x, problem));
