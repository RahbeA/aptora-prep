/**
 * Numbers and goals shared by every simulator. Plain functions, no React, so they run under `node --test`.
 */

export const MINUS = "−";
const EPS = 1e-6;

/** A number for people: at most `dp` decimals, a real minus sign, never -0 or NaN. */
export function fmt(n: number, dp = 2): string {
  if (!Number.isFinite(n)) return "—";
  const f = 10 ** dp;
  const r = Math.round(n * f) / f;
  return r === 0 ? "0" : String(r).replace("-", MINUS);
}

/** With a sign in front of positives too: +3, −2, 0. */
export const signed = (n: number, dp = 2) => (n > 0 ? "+" : "") + fmt(n, dp);

/** " + 3" or " − 3", for the middle of an expression. */
export const plusMinus = (n: number, dp = 2) => (n < 0 ? ` ${MINUS} ` : " + ") + fmt(Math.abs(n), dp);

export const clamp = (v: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, v));

/** Snap to the step grid and clamp, without float dust (0.1 + 0.2 stays 0.3). */
export function snap(v: number, step: number, lo: number, hi: number): number {
  const s = Math.round(v / step) * step;
  const dp = (String(step).split(".")[1] ?? "").length;
  return clamp(Number(s.toFixed(dp)), lo, hi);
}

export const gcd = (a: number, b: number): number => (b ? gcd(b, a % b) : Math.abs(a));

/** Drop values within float noise of zero, then round away noise (0.49999999 → 0.5). */
export const clean = (n: number) => (Math.abs(n) < 1e-9 ? 0 : Math.round(n * 1e9) / 1e9);

export type Range = { min?: number; max?: number };
export type When = Record<string, unknown>;
export type Goal = { text: string; when: When };

const isRange = (v: unknown): v is Range => !!v && typeof v === "object" && !Array.isArray(v);

/** Does one reported value meet one goal value? Numbers match within float noise or inside {min, max}. */
export function matchValue(want: unknown, got: unknown): boolean {
  if (isRange(want)) {
    if (typeof got !== "number") return false;
    return (want.min === undefined || got >= want.min - EPS) && (want.max === undefined || got <= want.max + EPS);
  }
  if (typeof want === "number") return typeof got === "number" && Math.abs(got - want) < EPS;
  return want === got;
}

/** Every key of `when` that the engine reports matches. Keys the engine handles itself are skipped. */
export function matchAll(when: When, report: Record<string, unknown>, skip: string[] = []): boolean {
  return Object.entries(when).every(([k, v]) => skip.includes(k) || (k in report && matchValue(v, report[k])));
}

/** A point [x, y] as written in a goal. */
export const isPoint = (v: unknown): v is [number, number] =>
  Array.isArray(v) && v.length === 2 && typeof v[0] === "number" && typeof v[1] === "number";

/** Goals stay done once met: OR the new results into the old ones. */
export const stick = (old: boolean[], now: boolean[]) => now.map((x, i) => x || !!old[i]);
