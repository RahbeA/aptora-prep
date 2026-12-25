import { Check, RotateCcw, TriangleAlert, X } from "lucide-react";
import { useState } from "react";
import type { PQuestion, QResponse, Reveal } from "../../../lib/practice";
import { questionReading } from "./QuestionView";
import { keyResponse } from "./keyResponse";
import { miniAction } from "./miniAction";
import { kindFor } from "./registry";

/** What a mini check needs back from the server: the reveal for the answer it sent. */
export type MiniResult = Reveal & { correct: boolean };

/** A small question inside another step (video practice, trap spotlight). Graded by the server like any
 *  question, never gating. One button: Check, then after a miss (the right answer is already marked and
 *  explained) Got it, which settles this question and calls `onDone` so the step can move to the next one.
 *  Got it sends nothing to the server: the answer they gave is already recorded. */
export function MiniCheck({ q, kicker, grade, onDone }: { q: PQuestion; kicker: string; grade: (r: QResponse) => Promise<MiniResult>; onDone?: () => void }) {
  const def = kindFor(q.kind);
  const [value, setValue] = useState<QResponse | null>(null);
  const [result, setResult] = useState<MiniResult | null>(null);
  const [acknowledged, setAcknowledged] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const ready = def.ready(value, q);
  const submit = async () => {
    if (!ready || busy || !value) return;
    setBusy(true);
    setError("");
    try {
      setResult(await grade(value));
    } catch {
      setError("Couldn't check that. Your answer is still here, so try again.");
    } finally {
      setBusy(false);
    }
  };
  const again = () => {
    setResult(null);
    setValue(null);
  };
  const gotIt = () => {
    setAcknowledged(true);
    onDone?.();
  };
  const r = result?.correct;
  const action = miniAction(result, !!result && !!keyResponse(result), acknowledged);
  const kind = { q, value, onChange: (v: QResponse) => { setValue(v); setError(""); }, locked: busy || !!result, reveal: result,
    onSubmit: ready && !result ? () => void submit() : undefined };
  return (
    <section aria-label={kicker} className="flex min-w-0 flex-col gap-3 rounded-2xl border border-line bg-white p-4 sm:p-5">
      <span className="text-[12px] font-bold uppercase tracking-[0.06em] text-slate-500">{kicker}</span>
      <p className={`whitespace-pre-line font-display text-lg font-semibold leading-snug ${q.math ? "tabular-nums" : ""}`}>{q.prompt}</p>
      {questionReading(def, kind, true)}
      <def.Component {...kind} />
      <div aria-live="polite" className="flex flex-col gap-2">
        {result && (
          <div className={`flex flex-col gap-1.5 rounded-xl p-3 text-[15px] leading-relaxed ${r ? "bg-green-50" : "bg-red-50"}`}>
            <p className="flex items-center gap-2 font-bold">
              {r ? <Check className="size-[18px] text-green-700" aria-hidden="true" /> : <X className="size-[18px] text-red-700" aria-hidden="true" />}
              {r ? "Correct." : "Not quite."}
            </p>
            {!r && result.trap && (
              <p className="flex items-start gap-1.5 text-[14px] font-semibold text-amber-900"><TriangleAlert className="mt-0.5 size-[15px] shrink-0" aria-hidden="true" />Trap: {result.trap.text}</p>
            )}
            {result.explanation && <p className="text-slate-700">{result.explanation}</p>}
          </div>
        )}
        {error && <p role="alert" className="text-[14px] font-semibold text-red-700">{error}</p>}
      </div>
      <div className="flex flex-wrap gap-2">
        {action === "check" ? (
          <button type="button" onClick={() => void submit()} disabled={!ready || busy}
            className="min-h-11 cursor-pointer rounded-xl bg-blue-deep px-4 text-[15px] font-bold text-white disabled:cursor-default disabled:bg-slate-300 focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-blue-deep">
            {busy ? "Checking…" : "Check answer"}
          </button>
        ) : action === "got_it" ? (
          <button type="button" onClick={gotIt}
            className="min-h-11 cursor-pointer rounded-xl bg-blue-deep px-4 text-[15px] font-bold text-white focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-blue-deep">
            Got it
          </button>
        ) : action === "retry" ? (
          <button type="button" onClick={again}
            className="flex min-h-11 cursor-pointer items-center gap-1.5 rounded-xl border border-slate-300 bg-white px-4 text-[15px] font-bold text-navy focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-blue-deep">
            <RotateCcw className="size-4" aria-hidden="true" />Try again
          </button>
        ) : null}
      </div>
    </section>
  );
}
