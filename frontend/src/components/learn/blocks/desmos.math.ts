/** Pure helpers for the Desmos lesson block (desmos.tsx), kept apart so node can test them. */
type Check = { type: "point"; answer: [number, number]; tol?: number } | { type: "value"; answer: number; tol?: number } | { type: "expression"; answer: string; tol?: number };

const num = (t: string) => {
  const m = t.trim().match(/^(-?\d+(?:\.\d+)?)(?:\s*\/\s*(-?\d+(?:\.\d+)?))?$/);
  if (!m) return null;
  const v = m[2] !== undefined ? Number(m[1]) / Number(m[2]) : Number(m[1]);
  return Number.isFinite(v) ? v : null;
};

/** What the student typed: "(7, 16)" / "7, 16" for a point, "22" or "7/2" for a value. Expressions are
 * only checked on the graph. */
export function typedMatches(check: Check, text: string) {
  const tol = check.tol ?? 0.01;
  if (check.type === "value") {
    const v = num(text);
    return v !== null && Math.abs(v - check.answer) <= tol;
  }
  if (check.type === "point") {
    const parts = text.replace(/[()\s]/g, "").split(",");
    if (parts.length !== 2) return false;
    const [x, y] = parts.map(num);
    return x !== null && y !== null && Math.abs(x - check.answer[0]) <= tol && Math.abs(y - check.answer[1]) <= tol;
  }
  return false;
}
