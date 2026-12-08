import { fmt, isPoint, matchAll, MINUS, plusMinus, type When } from "./num.ts";

export const GRAPH_MODES = ["line", "parabola"] as const;
export type GraphMode = (typeof GRAPH_MODES)[number];
export type GraphState = { mode: GraphMode; m: number; b: number; a: number; h: number; k: number };
export const GRAPH_START: GraphState = { mode: "line", m: 1, b: 0, a: 0.5, h: 0, k: 0 };

export function yAt(s: GraphState, x: number): number {
  return s.mode === "parabola" ? s.a * (x - s.h) ** 2 + s.k : s.m * x + s.b;
}

/** A coefficient in front of x: 1 → "", −1 → "−". */
const coef = (n: number) => (n === 1 ? "" : n === -1 ? MINUS : fmt(n));

export function equation(s: GraphState): string {
  if (s.mode === "line") return "y = " + (s.m === 0 ? fmt(s.b) : coef(s.m) + "x" + (s.b ? plusMinus(s.b) : ""));
  if (s.a === 0) return "y = " + fmt(s.k);
  return "y = " + coef(s.a) + (s.h === 0 ? "x²" : "(x" + plusMinus(-s.h) + ")²") + (s.k ? plusMinus(s.k) : "");
}

export const graphReport = (s: GraphState) => ({ mode: s.mode, m: s.m, b: s.b, a: s.a, h: s.h, k: s.k });

/** `through: [x, y]` means the curve passes through that point. */
export function graphTest(when: When, s: GraphState): boolean {
  if ("through" in when) {
    const p = when.through;
    if (!isPoint(p) || Math.abs(yAt(s, p[0]) - p[1]) > 1e-9) return false;
  }
  return matchAll(when, graphReport(s), ["through"]);
}

/** SVG path of the curve on a grid of `unit` px with the origin at (cx, cy), clipped to the view. */
export function curvePath(s: GraphState, cx: number, cy: number, unit: number, span = 8): string {
  const pts: string[] = [];
  for (let i = -span * 8; i <= span * 8; i++) {
    const x = i / 8;
    const y = yAt(s, x);
    if (Math.abs(y) < 40) pts.push(`${(cx + x * unit).toFixed(1)} ${(cy - y * unit).toFixed(1)}`);
  }
  return pts.length ? "M" + pts.join("L") : "";
}
