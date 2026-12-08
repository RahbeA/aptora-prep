import { clamp, matchAll, type When } from "./num.ts";

export const DATA_MODES = ["bar", "scatter"] as const;
export type DataMode = (typeof DATA_MODES)[number];

export const mean = (v: number[]) => (v.length ? v.reduce((a, b) => a + b, 0) / v.length : 0);
export function median(v: number[]): number {
  if (!v.length) return 0;
  const s = v.slice().sort((a, b) => a - b);
  const m = Math.floor(s.length / 2);
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}

/** Scores are whole numbers from 0 to 100; anything typed is clamped, junk is ignored. */
export function setValue(v: number[], i: number, n: number): number[] {
  if (!Number.isFinite(n)) return v;
  return v.map((x, j) => (j === i ? clamp(Math.round(n), 0, 100) : x));
}

/** `gap` is the median minus the mean: positive when the mean sits below the median. */
export function dataReport(v: number[]) {
  const a = mean(v), d = median(v);
  return { mean: a, median: d, gap: d - a };
}

export const dataTest = (when: When, v: number[], mode: DataMode) => matchAll(when, { ...dataReport(v), mode });
