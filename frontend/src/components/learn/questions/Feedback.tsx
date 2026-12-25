import { BookOpen, Check, ChevronDown, ChevronUp, MessageCircle, RotateCcw, Sparkles, TriangleAlert, X } from "lucide-react";
import { useState } from "react";
import { Link, useLocation } from "react-router";
import type { Confidence as Conf, PQuestion, Reveal } from "../../../lib/practice";
import { paths } from "../../../routes";
import { Ace } from "../../Ace";
import { FEATURE_TUTOR } from "../../../lib/features";
import { confidenceLine } from "./Confidence";
import type { KindDef } from "./types";

/** Keep short math like "x = 4" from breaking across lines. */
const nb = (t: string) => t.replace(/ ([=+−<>≤≥]) /g, " $1 ");

/** The card after Submit: right or wrong in words, the answer, the named trap, the explanation, why the
 *  others are wrong (collapsed), a confidence line when the answer counted, and links onward. */
export function Feedback({ q, def, reveal, confidence, counted, onAsk, hideExplanation = false, onShowExplanation }: {
  q: PQuestion;
  def: KindDef;
  reveal: Reveal;
  confidence: Conf | null;
  /** Whether this attempt was the one recorded. Confidence lines only make sense then. */
  counted: boolean;
  onAsk?: () => void;
  hideExplanation?: boolean;
  onShowExplanation?: () => void;
}) {
  const [open, setOpen] = useState(false);
  const { pathname } = useLocation();
  // Inside that lesson already: a chip linking to this same page is noise.
  const lessonLink = reveal.lesson && pathname.replace(/\/$/, "") !== paths.lesson(reveal.lesson.slug) ? reveal.lesson : null;
  const r = reveal.correct;
  const head = def.head ? def.head(reveal, q) : r ? "Correct" : "Incorrect";
  const conf = counted ? confidenceLine(confidence, r) : "";
  return (
    <section aria-live="polite" className={`min-w-0 overflow-hidden rounded-2xl border bg-white ${r ? "border-green-200" : "border-red-200"}`}>
      <div className={`flex flex-wrap items-center gap-x-2.5 gap-y-1 py-2.5 pl-3.5 pr-[18px] ${r ? "bg-green-50" : "bg-red-50"}`}>
        <Ace skin="student" mood={r ? "happy" : "encouraging"} intro={r ? "correct" : "incorrect"} track={false} className="size-10 shrink-0" />
        <span className={`grid size-6 place-items-center rounded-full text-white ${r ? "bg-green-700" : "bg-red-600"}`} aria-hidden="true">
          {r ? <Check className="size-3.5" strokeWidth={3} /> : <X className="size-3.5" strokeWidth={3} />}
        </span>
        <span className="font-display text-lg font-bold">{head}</span>
        {def.showAnswer && reveal.answer_label && <span className="ml-auto text-[13px] text-slate-600">Answer: <strong className="text-navy">{nb(reveal.answer_label)}</strong></span>}
      </div>
      <div className="flex flex-col gap-3.5 p-[18px]">
        {reveal.trap && (
          <span className="inline-flex items-center gap-[7px] self-start rounded-[9px] border border-amber-300 bg-[#fff7ea] px-[11px] py-[7px] text-[13px] font-bold leading-snug text-amber-800">
            <TriangleAlert className="size-[15px] shrink-0" aria-hidden="true" /><span>Trap: {reveal.trap.text}</span>
          </span>
        )}
        {hideExplanation ? (
          <button type="button" onClick={onShowExplanation} className="cursor-pointer self-start text-sm font-semibold text-blue-deep">Show explanation</button>
        ) : (
          <p className="leading-[1.65] text-slate-700">{!r && reveal.why ? <>{nb(reveal.why)} </> : null}{nb(reveal.explanation)}</p>
        )}
        {!hideExplanation && reveal.wrongs.length > 0 && (
          <div className="overflow-hidden rounded-xl border border-line">
            <button type="button" onClick={() => setOpen(!open)} aria-expanded={open}
              className="flex min-h-12 w-full cursor-pointer items-center justify-between gap-2.5 bg-canvas px-3.5 text-left text-sm font-semibold text-navy">
              Why the others are wrong
              <span className="flex items-center gap-1.5 font-medium text-slate-600">{open ? "Hide" : "Show"}{open ? <ChevronUp className="size-[18px]" aria-hidden="true" /> : <ChevronDown className="size-[18px]" aria-hidden="true" />}</span>
            </button>
            {open && (
              <div className="flex flex-col gap-2.5 border-t border-line p-3.5">
                {reveal.wrongs.map((w) => {
                  const mine = q.kind === "mcq" && w.label[0] === "ABCDEFGH"[Number(reveal.response.choice)];
                  return <p key={w.label} className="text-sm leading-normal text-slate-600"><strong className="text-navy">{w.label}{mine ? " (your pick)" : ""}</strong> {nb(w.text)}</p>;
                })}
              </div>
            )}
          </div>
        )}
        {conf && (
          <p className="flex gap-2 text-sm leading-normal text-slate-600">
            {r ? <Sparkles className="mt-0.5 size-4 shrink-0 text-blue-deep" aria-hidden="true" /> : <RotateCcw className="mt-0.5 size-4 shrink-0 text-blue-deep" aria-hidden="true" />}
            <span>{conf}</span>
          </p>
        )}
        <div className="flex flex-wrap gap-2 border-t border-slate-100 pt-3.5 text-[13px] font-semibold">
          <Link to={paths.skill(q.skill.slug)} className="flex min-h-11 items-center rounded-[10px] bg-sky px-3 text-blue-deep">Skill: {q.skill.name}</Link>
          {lessonLink && (
            <Link to={paths.lesson(lessonLink.slug)} className="flex min-h-11 items-center gap-1.5 rounded-[10px] bg-slate-100 px-3 text-slate-700">
              <BookOpen className="size-[15px]" aria-hidden="true" />{lessonLink.title}
            </Link>
          )}
          {FEATURE_TUTOR && onAsk && (
            <button type="button" onClick={onAsk} className="flex min-h-11 cursor-pointer items-center gap-1.5 rounded-[10px] bg-navy px-3 text-white">
              <MessageCircle className="size-[15px]" aria-hidden="true" />Ask Ace
            </button>
          )}
        </div>
      </div>
    </section>
  );
}
