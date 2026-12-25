/** The right answer in the shape the server grades, built from what a reveal already shows the student.
 *  Used after a miss so "Got it, continue" can pass the check without making them re-enter the marked answer.
 *  Null when the reveal doesn't carry it (typed answers), so those keep Retry. The server still decides. */
export function keyResponse(reveal: { kind: string; answer: number | null; solution: Record<string, unknown> | null }): Record<string, unknown> | null {
  if (reveal.kind === "mcq") return typeof reveal.answer === "number" ? { choice: reveal.answer } : null;
  const s = reveal.solution;
  if (!s || typeof s !== "object") return null;
  if (reveal.kind === "spot_mistake") return typeof s.wrong_step === "number" ? { step: s.wrong_step } : null;
  if (reveal.kind === "highlight") return Array.isArray(s.sentences) && typeof s.sentences[0] === "number" ? { sentence: s.sentences[0] } : null;
  if (["tap_fix", "order", "match", "graph"].includes(reveal.kind)) return s;
  return null;
}
