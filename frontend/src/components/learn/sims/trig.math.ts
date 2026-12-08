import { clean, fmt, matchAll, type When } from "./num.ts";

export const TRIG_MODES = ["circle", "triangle"] as const;
export type TrigMode = (typeof TRIG_MODES)[number];
export type TrigState = { mode: TrigMode; angle: number };

/** Angles the triangle view allows: it has to stay a right triangle. */
export const triangleAngle = (a: number) => Math.max(5, Math.min(85, Math.round(a)));

export function ratios(angle: number) {
  const r = (angle * Math.PI) / 180;
  const sin = clean(Math.sin(r));
  const cos = clean(Math.cos(r));
  return { sin, cos, tan: cos === 0 ? null : clean(sin / cos) };
}

/** Two decimals, and tan at 90° and 270° is "undefined", never a huge number. */
export const show = (v: number | null) => (v === null ? "None" : fmt(v));

export function trigReport(s: TrigState) {
  const { sin, cos, tan } = ratios(s.angle);
  return { mode: s.mode, angle: s.angle, sin, cos, tan, sin_eq_cos: Math.abs(sin - cos) < 1e-9 };
}

export const trigTest = (when: When, s: TrigState) => matchAll(when, trigReport(s));

/** The angle (0 to 359) pointed at by a vector from the center, y up. */
export function angleOf(dx: number, dy: number): number {
  const a = Math.round((Math.atan2(dy, dx) * 180) / Math.PI);
  return a < 0 ? a + 360 : a;
}
