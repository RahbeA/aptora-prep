import type { ComponentType } from "react";
import type { PQuestion, QResponse, Reveal } from "../../../lib/practice";

export type { PQuestion, QResponse, Reveal };

/** What every question kind gets. `value` is the student's answer in the server's response shape for the
 *  kind (null until they start). `locked` is true while saving or once graded. `reveal` is set once graded:
 *  mark the answer from `reveal.response` and `reveal.solution`, never from anything sent earlier. */
export type KindProps = {
  q: PQuestion;
  value: QResponse | null;
  onChange: (v: QResponse) => void;
  locked: boolean;
  reveal: Reveal | null;
  /** Submit from inside the control (Enter in a text box). Only called when the answer is ready. */
  onSubmit?: () => void;
};

/** One question kind. Register it in registry.ts and in backend/learning/graders.py. */
export type KindDef = {
  kind: string;
  /** The kicker above the prompt, e.g. "Spot the mistake". Empty for plain multiple choice. */
  kicker: string;
  Component: ComponentType<KindProps>;
  /** Whether `value` is a full answer, so Submit can be pressed. */
  ready: (value: QResponse | null, q: PQuestion) => boolean;
  /** Feedback heading once graded. Defaults to Correct / Incorrect. */
  head?: (reveal: Reveal, q: PQuestion) => string;
  /** Show "Answer: …" in the feedback heading. Off for kinds whose marks show the answer in place. */
  showAnswer?: boolean;
  /** Kinds that lay out their own reading panel beside the prompt (highlight). */
  Passage?: ComponentType<KindProps>;
};

/** Small readers for the loose JSON in `data`, `response` and `solution`. */
export const num = (v: unknown): number | null => (typeof v === "number" && Number.isFinite(v) ? v : null);
export const int = (v: unknown): number | null => (typeof v === "number" && Number.isInteger(v) ? v : null);
export const str = (v: unknown): string => (typeof v === "string" ? v : v == null ? "" : String(v));
export const list = (v: unknown): unknown[] => (Array.isArray(v) ? v : []);
export const obj = (v: unknown): Record<string, unknown> => (v && typeof v === "object" && !Array.isArray(v) ? (v as Record<string, unknown>) : {});
/** A number for display: − for minus, no "-0", no long decimals. */
export const fmt = (n: number) => {
  const r = Math.round(n * 1000) / 1000;
  return (Object.is(r, -0) ? 0 : r).toString().replace("-", "−");
};
