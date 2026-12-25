import { X } from "lucide-react";
import type { WorkedStep } from "../../../lib/courses";
import { field, inputCls } from "../../ops/ui";
import { BoxView, MathLine, Rich } from "../bits";
import type { BlockDef, Data } from "./types";
import { arr, lines, s, ta, toLines } from "./util";
import { looksMath, splitQuote } from "./worked.text";

export const worked: BlockDef<WorkedStep> = {
  kind: "worked",
  name: "Worked example",
  titled: true,
  gates: false,
  template: { kind: "worked", label: "Worked example", title: "", setup: { lines: [""] }, steps: [{ t: "", m: "" }] },
  // state: how many steps are revealed (starts at 2).
  Player: ({ step: w, lesson, state, setState }) => {
    const shown = typeof state === "number" ? state : Math.min(2, w.steps.length);
    // A quote that packs passage, question and choices into one string is shown as three parts.
    const parts = w.setup.quote && !w.setup.table ? splitQuote(w.setup.quote) : null;
    return (
      <>
        <h1 className="text-[clamp(26px,3vw,34px)] font-extrabold tracking-[-0.02em]">{w.title}</h1>
        {parts ? (
          <div className="flex flex-col gap-4 rounded-[14px] border border-line bg-canvas p-[18px]">
            <blockquote className="whitespace-pre-line font-passage text-[18px] leading-[1.7] text-navy"><Rich text={parts.passage} /></blockquote>
            <p className="border-t border-line pt-4 text-[17px] font-semibold leading-snug text-navy"><Rich text={parts.question} /></p>
            <ol className="flex flex-col gap-2 text-[16px] leading-relaxed text-slate-700">
              {parts.choices.map((c) => (
                <li key={c.letter} className="flex gap-2.5"><span className="font-bold text-navy">{c.letter}</span><span className="min-w-0"><Rich text={c.text} /></span></li>
              ))}
            </ol>
          </div>
        ) : (
          <BoxView box={w.setup} tone="soft" />
        )}
        <ol className="flex flex-col gap-2.5" aria-live="polite">
          {w.steps.slice(0, shown).map((x, i) => (
            <li key={i} className="flex gap-3.5 rounded-xl border border-line bg-white p-3.5">
              <span className="grid size-7 shrink-0 place-items-center rounded-full bg-navy text-[13px] font-bold text-white">{i + 1}</span>
              <span className="flex min-w-0 flex-col gap-1">
                <span className="font-semibold">{x.t}</span>
                {x.m && (lesson.math || looksMath(x.m)
                  ? <span className="break-words font-mono text-slate-600">{x.m}</span>
                  : <span className="break-words text-[16px] leading-relaxed text-slate-700">{x.m}</span>)}
              </span>
            </li>
          ))}
        </ol>
        {shown < w.steps.length && (
          <button type="button" onClick={() => setState(shown + 1)} className="min-h-[42px] cursor-pointer self-start rounded-[10px] border border-dashed border-slate-400 bg-white px-4 font-semibold text-navy hover:border-blue">
            Show next step
          </button>
        )}
      </>
    );
  },
  Editor: ({ st, upd }) => (
    <>
      <label className={field}>Problem lines<textarea rows={2} value={lines((st.setup as Data | undefined)?.lines)} onChange={(e) => upd({ setup: { ...(st.setup as Data), lines: toLines(e.target.value) } })} className={`${ta} font-mono`} /></label>
      {arr<Data>(st.steps).map((x, i) => (
        <div key={i} className="grid grid-cols-[1fr_1fr_auto] gap-1.5 max-[700px]:grid-cols-1">
          <input value={s(x.t)} placeholder={`Step ${i + 1} explanation`} onChange={(e) => upd({ steps: arr<Data>(st.steps).map((y, j) => (j === i ? { ...y, t: e.target.value } : y)) })} className={inputCls} />
          <input value={s(x.m)} placeholder="Math (optional)" onChange={(e) => upd({ steps: arr<Data>(st.steps).map((y, j) => (j === i ? { ...y, m: e.target.value } : y)) })} className={`${inputCls} font-mono`} />
          <button type="button" aria-label="Remove line" onClick={() => upd({ steps: arr<Data>(st.steps).filter((_, j) => j !== i) })} className="p-1 text-slate"><X className="size-3.5" /></button>
        </div>
      ))}
      <button type="button" onClick={() => upd({ steps: [...arr<Data>(st.steps), { t: "", m: "" }] })} className="self-start text-[12px] font-semibold text-blue-deep">+ Add line</button>
    </>
  ),
  Preview: ({ st }) => (
    <>
      <BoxView box={{ lines: arr<string>((st.setup as Data | undefined)?.lines) }} />
      <ol className="flex flex-col gap-2">{arr<Data>(st.steps).map((x, i) => (
        <li key={i} className="flex gap-2 text-[14px]"><span className="grid size-6 shrink-0 place-items-center rounded-full bg-navy text-[12px] font-bold text-white">{i + 1}</span>
          <span><Rich text={s(x.t)} />{s(x.m) && <MathLine line={s(x.m)} className="mt-1 font-mono text-[14px] text-blue-deep" />}</span></li>
      ))}</ol>
    </>
  ),
};
