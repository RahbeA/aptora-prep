import { matchAll, type When } from "./num.ts";

export type Pt = [number, number];
export type Tri = [Pt, Pt, Pt];
export const GEO_START: Tri = [[110, 340], [490, 360], [330, 80]];
export const BOUNDS = { x0: 40, x1: 560, y0: 40, y1: 400 };
const MIN_AREA = 9000; // twice the area, in view units: keeps the triangle from going flat

/** The three corner angles in degrees, unrounded. */
export function rawAngles(p: Tri): [number, number, number] {
  const ang = (i: number) => {
    const [a, b, c] = [p[i], p[(i + 1) % 3], p[(i + 2) % 3]];
    const u = [b[0] - a[0], b[1] - a[1]], v = [c[0] - a[0], c[1] - a[1]];
    return (Math.atan2(Math.abs(u[0] * v[1] - u[1] * v[0]), u[0] * v[0] + u[1] * v[1]) * 180) / Math.PI;
  };
  return [ang(0), ang(1), ang(2)];
}

/** Whole-degree angles that always add to exactly 180: round down, then give the leftover degrees to
 *  the corners with the largest remainders. */
export function angles(p: Tri): [number, number, number] {
  const raw = rawAngles(p);
  const d = raw.map(Math.floor) as [number, number, number];
  const order = [0, 1, 2].sort((a, b) => raw[b] - d[b] - (raw[a] - d[a]));
  for (let k = 0, rest = 180 - d[0] - d[1] - d[2]; k < rest; k++) d[order[k % 3]]++;
  return d;
}

export const twiceArea = (p: Tri) => Math.abs((p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0]));

/** Move corner i to q (clamped to the board), unless the triangle would go nearly flat. */
export function moveCorner(p: Tri, i: number, q: Pt): Tri | null {
  const c: Pt = [Math.max(BOUNDS.x0, Math.min(BOUNDS.x1, q[0])), Math.max(BOUNDS.y0, Math.min(BOUNDS.y1, q[1]))];
  const next = p.map((x, j) => (j === i ? c : x)) as Tri;
  return twiceArea(next) > MIN_AREA ? next : null;
}

export function geoReport(p: Tri) {
  const d = angles(p);
  return { right_angle: d.includes(90), two_equal: d[0] === d[1] || d[1] === d[2] || d[0] === d[2] };
}

export const geoTest = (when: When, p: Tri) => matchAll(when, geoReport(p));
