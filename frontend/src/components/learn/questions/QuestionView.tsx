import { RotateCcw } from "lucide-react";
import type { ReactNode } from "react";
import type { Confidence as Conf, PQuestion, QResponse, Reveal } from "../../../lib/practice";
import { DataTable } from "../../ds/table";
import { Rich } from "../bits";
import { Confidence } from "./Confidence";
import { Feedback } from "./Feedback";
import { kindFor } from "./registry";
import type { KindDef, KindProps } from "./types";

export type QuestionViewProps = {
  q: PQuestion;
  /** Where this question sits, e.g. "Check 2 of 6" or "Question 3 of 10". */
  position?: string;
  value: QResponse | null;
  onChange: (v: QResponse) => void;
  confidence: Conf | null;
  onConfidence: (c: Conf | null) => void;
  /** Set once graded. */
  reveal: Reveal | null;
  /** Whether the graded attempt was the one recorded (first try). */
  counted?: boolean;
  busy?: boolean;
  /** A failed save: the answer is kept and `onRetry` sends it again. */
  error?: string;
  onRetry?: () => void;
  /** Answers saved but not shown yet (timed sets and mastery checks). */
  savedNote?: ReactNode;
  onAsk?: () => void;
  /** Two columns at ≥ 900px when there's a passage, like the test. Lessons stack. */
  split?: boolean;
  hideExplanation?: boolean;
  onShowExplanation?: () => void;
  /** Hide the confidence picker (e.g. once a deferred answer is saved). */
  noConfidence?: boolean;
  /** Enter-to-submit from controls that take typing. */
  onSubmit?: () => void;
};

/** What a question needs on screen to be answerable besides its prompt: the kind's own reading panel, or the
 *  passage and table. Null when it has none. Every place that shows a question must show this too. */
export function questionReading(def: KindDef, kind: KindProps, compact = false): ReactNode {
  const { q } = kind;
  if (def.Passage) return <def.Passage {...kind} />;
  if (!q.passage && !q.table) return null;
  return (
    <div className="flex min-w-0 flex-col gap-4">
      {q.passage && (
        <p className={`max-w-[580px] whitespace-pre-line font-passage text-slate-800 ${compact ? "text-[16px] leading-[1.7]" : "text-lg leading-[1.8] sm:text-[19px]"}`}>
          <Rich text={q.passage} mark="bg-transparent underline decoration-2 underline-offset-4 px-0" />
        </p>
      )}
      {q.table && <DataTable table={q.table} />}
    </div>
  );
}

/** One question, any kind: prompt, the kind's own control, the optional confidence picker, then feedback.
 *  The Submit / Retry / Next buttons belong to the page's footer. */
export function QuestionView(p: QuestionViewProps) {
  const { q, reveal } = p;
  const def = kindFor(q.kind);
  const locked = !!p.busy || !!reveal || !!p.savedNote;
  const ready = def.ready(p.value, q);
  const onSubmit = p.onSubmit;
  const kind = { q, value: p.value, onChange: p.onChange, locked, reveal, onSubmit: ready && !locked && onSubmit ? onSubmit : undefined };
  const reading = questionReading(def, kind);
  const kicker = [p.position, def.kicker].filter(Boolean).join(" · ");
  const body = (
    <div className="flex w-full min-w-0 flex-col gap-[18px]" data-question={q.id} data-kind={q.kind}>
      <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-[13px]">
        {kicker && <span className="font-bold text-blue-deep">{kicker}</span>}
        {q.tag && <span className="text-slate">{q.tag}</span>}
      </div>
      <p className={`whitespace-pre-line text-pretty font-display text-xl font-semibold leading-[1.4] sm:text-2xl ${q.math ? "tabular-nums" : ""}`}>{q.prompt}</p>
      {!p.split && reading}
      <def.Component {...kind} />
      {ready && !reveal && !p.savedNote && !p.noConfidence && <Confidence value={p.confidence} onChange={p.onConfidence} />}
      {p.busy && <p aria-live="polite" className="text-sm text-slate-600">Saving your answer…</p>}
      {p.error && (
        <div role="alert" className="flex flex-wrap items-center gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-[15px] text-red-800">
          <span className="flex-1">{p.error} Your answer is still here.</span>
          {p.onRetry && <button type="button" onClick={p.onRetry} className="btn btn-secondary btn-sm min-h-11"><RotateCcw className="size-4" aria-hidden="true" />Try again</button>}
        </div>
      )}
      {p.savedNote}
      {reveal && <Feedback q={q} def={def} reveal={reveal} confidence={p.confidence} counted={p.counted ?? true} onAsk={p.onAsk}
        hideExplanation={p.hideExplanation} onShowExplanation={p.onShowExplanation} />}
    </div>
  );
  if (p.split && reading) {
    return (
      <div className="flex flex-1 flex-wrap items-stretch">
        <section aria-label="Reading" className={`min-w-0 flex-[1_1_420px] border-line bg-[#fbfcfe] px-[clamp(16px,4vw,56px)] py-8 min-[900px]:border-r ${def.Passage ? "max-[899px]:order-2" : ""}`}>{reading}</section>
        <section className="flex min-w-0 flex-[1_1_460px] justify-center px-[clamp(16px,4vw,56px)] pb-8 pt-8"><div className="w-full max-w-[640px]">{body}</div></section>
      </div>
    );
  }
  return p.split ? <div className="flex flex-1 justify-center px-4 pb-8 pt-8 sm:px-10"><div className="w-full max-w-[720px]">{body}</div></div> : body;
}
