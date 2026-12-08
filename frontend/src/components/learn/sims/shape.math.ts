import { clean, fmt, matchAll, type When } from "./num.ts";

export const SHAPE_MODES = ["rectangle", "triangle", "circle", "box"] as const;
export type ShapeMode = (typeof SHAPE_MODES)[number];
export type ShapeState = { mode: ShapeMode; w: number; h: number; r: number; l: number; d: number; t: number; old: number[] | null };
export const SHAPE_START: ShapeState = { mode: "rectangle", w: 5, h: 3, r: 4, l: 3, d: 2, t: 2, old: null };
/** The largest each side may be, so doubling has room. */
export const MAX = { w: 12, h: 10, r: 5, l: 6, d: 6, t: 5 } as const;
type Key = keyof typeof MAX;

export const keys = (m: ShapeMode): Key[] => (m === "circle" ? ["r"] : m === "box" ? ["l", "d", "t"] : ["w", "h"]);
export const sides = (s: ShapeState) => keys(s.mode).map((k) => s[k]);

/** The triangle's apex sits over 35% of the base, so its slanted sides are these. */
export const slants = (s: ShapeState) => [Math.hypot(s.w * 0.35, s.h), Math.hypot(s.w * 0.65, s.h)];

export function measures(s: ShapeState) {
  const tri = s.mode === "triangle";
  return {
    mode: s.mode, w: s.w, h: s.h, r: s.r, l: s.l, d: s.d, t: s.t,
    area: s.mode === "rectangle" ? s.w * s.h : tri ? (s.w * s.h) / 2 : s.mode === "circle" ? clean(Math.PI * s.r * s.r) : 0,
    perimeter: s.mode === "rectangle" ? 2 * (s.w + s.h) : tri ? clean(s.w + slants(s)[0] + slants(s)[1]) : 0,
    area_pi: s.mode === "circle" ? s.r * s.r : 0,
    volume: s.mode === "box" ? s.l * s.d * s.t : 0,
    surface: s.mode === "box" ? 2 * (s.l * s.d + s.l * s.t + s.d * s.t) : 0,
    doubled: !!s.old,
  };
}

export const shapeTest = (when: When, s: ShapeState) => matchAll(when, measures(s));

export const canDouble = (s: ShapeState) => keys(s.mode).every((k) => s[k] * 2 <= MAX[k]);
export function double(s: ShapeState): ShapeState {
  if (!canDouble(s)) return s;
  const n = { ...s, old: sides(s) };
  for (const k of keys(s.mode)) n[k] = s[k] * 2;
  return n;
}

/** What doubling did, in words. */
export function compare(s: ShapeState): string {
  const o = s.old;
  if (!o) return "";
  if (s.mode === "circle") return `Radius × 2. Circumference × 2. Area × 4, from ${o[0] ** 2}π to ${s.r * s.r}π.`;
  if (s.mode === "box") return `Sides × 2. Surface area × 4. Volume × 8, from ${o[0] * o[1] * o[2]} to ${s.l * s.d * s.t}.`;
  const half = s.mode === "triangle" ? 2 : 1;
  return `Sides × 2. Perimeter × 2. Area × 4, from ${fmt((o[0] * o[1]) / half, 1)} to ${fmt((s.w * s.h) / half, 1)}.`;
}
