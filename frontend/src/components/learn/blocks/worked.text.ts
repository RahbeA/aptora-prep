/** Text helpers for worked examples. Pure, so they can be unit tested. */

/** Whether a step's detail reads as math (an equation or arithmetic), not a sentence. Math keeps the
 *  monospace face so columns line up; prose gets the normal body font. */
export function looksMath(text: string): boolean {
  const t = text.trim();
  if (!t) return false;
  const words = t.match(/[A-Za-z]{3,}/g)?.length ?? 0;
  const symbols = /[=<>≤≥±×÷√^]|\d\s*[+\-−*/]\s*[\dA-Za-z(]|[A-Za-z)]\s*[+\-−*/]\s*\d/.test(t);
  return symbols && words <= 4;
}

export type QuoteParts = { passage: string; question: string; choices: { letter: string; text: string }[] };

const CHOICES = /^A[.)]\s+([\s\S]+?)(?:\n|\s{2,})\s*B[.)]\s+([\s\S]+?)(?:\n|\s{2,})\s*C[.)]\s+([\s\S]+?)(?:\n|\s{2,})\s*D[.)]\s+([\s\S]+)$/;

/** Split a quote that packs a passage, a question and choices A to D into one string, so they can be
 *  shown apart. Only when the shape is certain: the last lines are "A. … B. … C. … D. …" (or "A) …"), the
 *  line before them is the question, and a passage comes before that. Anything else returns null and the
 *  text is shown as written. */
export function splitQuote(quote: string): QuoteParts | null {
  const at = quote.search(/\nA[.)]\s/);
  if (at < 0) return null;
  const m = CHOICES.exec(quote.slice(at + 1).trim());
  if (!m) return null;
  const texts = m.slice(1, 5).map((x) => x.trim());
  if (texts.some((x) => !x || x.includes("\n"))) return null;
  const before = quote.slice(0, at).trimEnd();
  const cut = before.lastIndexOf("\n");
  if (cut < 0) return null;
  const passage = before.slice(0, cut).trim();
  const question = before.slice(cut + 1).trim();
  if (!passage || !/[?:]$/.test(question)) return null;
  return { passage, question, choices: texts.map((text, i) => ({ letter: "ABCD"[i], text })) };
}
