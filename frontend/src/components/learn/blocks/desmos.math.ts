/** Pure helpers for the Desmos lesson block (desmos.tsx), kept apart so node can test them. */
type Check = { type: "point"; answer: [number, number]; tol?: number } | { type: "value"; answer: number; tol?: number } | { type: "expression"; answer: string; tol?: number };

// A number as phones type it: "-3", "−3" (Unicode minus or en dash), ".5", "-.5", "2." or a fraction "7/2".
const NUM = "[-+]?(?:\\d+(?:\\.\\d*)?|\\.\\d+)";
const num = (t: string) => {
  const m = t.replace(/[\u2212\u2013\u2014]/g, "-").trim().match(new RegExp(`^(${NUM})(?:\\s*\\/\\s*(${NUM}))?$`));
  if (!m) return null;
  const v = m[2] !== undefined ? Number(m[1]) / Number(m[2]) : Number(m[1]);
  return Number.isFinite(v) ? v : null;
};

/** The check as the calculator frame takes it (backend/learning/embed/desmos.js runCheck). */
export function frameCheck(c: Check) {
  if (c.type === "point") return { kind: "point" as const, x: c.answer[0], y: c.answer[1], tol: c.tol };
  if (c.type === "value") return { kind: "value" as const, equals: c.answer, tol: c.tol };
  return { kind: "expression" as const, latex: c.answer, tol: c.tol };
}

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
