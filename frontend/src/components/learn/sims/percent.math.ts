import { clean, fmt, gcd, matchAll, MINUS, type When } from "./num.ts";

export const PERCENT_MODES = ["percent", "change", "ratio"] as const;
export type PercentMode = (typeof PERCENT_MODES)[number];
export type PercentState = { mode: PercentMode; p: number; whole: number; up: number; down: number; blue: number; yellow: number; total: number };
export const PERCENT_START: PercentState = { mode: "percent", p: 35, whole: 80, up: 10, down: -10, blue: 4, yellow: 2, total: 30 };

export const part = (s: PercentState) => clean((s.whole * s.p) / 100);
/** $100, then the first change, then the second change taken from the new price. */
export const prices = (s: PercentState): [number, number, number] => {
  const v1 = clean(100 * (1 + s.up / 100));
  return [100, v1, clean(v1 * (1 + s.down / 100))];
};
export const perBlock = (s: PercentState) => clean(s.total / (s.blue + s.yellow));

/** Money: whole dollars stay whole, anything else gets cents. */
export function money(n: number): string {
  const r = Math.round(n * 100) / 100;
  return (r < 0 ? MINUS : "") + "$" + (Number.isInteger(r) ? String(Math.abs(r)) : Math.abs(r).toFixed(2));
}
export const pct = (n: number) => (n > 0 ? "+" : n < 0 ? MINUS : "") + Math.abs(n) + "%";

/** 35% = 0.35 = 7/20 */
export function asFraction(p: number): string {
  const g = gcd(p, 100) || 1;
  return `${p}% = ${fmt(p / 100)} = ${p / g}/${100 / g}`;
}

export function percentReport(s: PercentState) {
  return { mode: s.mode, p: s.p, whole: s.whole, part: part(s), up: s.up, down: s.down, final: prices(s)[2], blue: s.blue, yellow: s.yellow, total: s.total };
}

export const percentTest = (when: When, s: PercentState) => matchAll(when, percentReport(s));

export function sentence(s: PercentState): { eq: string; note: string } {
  if (s.mode === "percent") return { eq: `${s.p}% of ${s.whole} = ${fmt(part(s))}`, note: asFraction(s.p) };
  if (s.mode === "change") {
    const [a, b, c] = prices(s);
    const off = clean(c - 100);
    return { eq: `${money(a)} → ${money(b)} → ${money(c)}`, note: off === 0 ? "Back to exactly $100." : `Overall, that's ${fmt(Math.abs(off))}% ${off < 0 ? "lower" : "higher"} than where it started.` };
  }
  return { eq: `${s.blue} : ${s.yellow} out of ${s.total} cups`, note: `${s.total} ÷ ${s.blue + s.yellow} blocks = ${fmt(perBlock(s))} per block` };
}
