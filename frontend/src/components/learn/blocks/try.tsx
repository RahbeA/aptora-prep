import { X } from "lucide-react";
import { useEffect, useState } from "react";
import type { TryStep } from "../../../lib/courses";
import { AnswerChoice } from "../../ds/controls";
import { field, inputCls } from "../../ops/ui";
import { BoxView, MathLine, Rich } from "../bits";
import type { BlockDef, Data } from "./types";
import { arr, s } from "./util";

export const tryBlock: BlockDef<TryStep> = {
  kind: "try",
  name: "Try it",
  titled: true,
  gates: false,
  template: { kind: "try", label: "Try it", title: "", prompt: "Pick an answer. You can try more than one.", choices: [{ label: "", correct: true, feedback: "" }, { label: "", correct: false, feedback: "" }] },
  // Ungraded. state: the index of the picked choice.
  Player: ({ step: t, state, setState }) => {
    const picked = typeof state === "number" ? state : null;
    const c = picked === null ? null : t.choices[picked];
    const demo = t.choices.some((x) => x.lines);
    const tone = c ? (c.correct ? "text-green-600" : "text-red-600") : "text-slate-400";
    return (
      <>
        <h1 className="text-[clamp(26px,3vw,34px)] font-extrabold tracking-[-0.02em]">{t.title}</h1>
        {demo && t.setup ? (
          <div className="rounded-[14px] border border-line p-5 font-mono text-lg leading-[2.1]">
            {(t.setup.lines ?? []).map((l, i) => <MathLine key={i} line={`  ${l}`} />)}
            {(c?.lines ?? t.setup.pending ?? []).map((l, i) => <MathLine key={`p${i}`} line={l} className={tone} />)}
            <div className={`mt-1 border-t-2 border-navy font-bold ${tone}`}>  {c?.result ?? t.setup.pending_result ?? "?"}</div>
          </div>
        ) : (
          t.setup && <BoxView box={t.setup} />
        )}
        <div className={demo ? "flex flex-wrap gap-2" : "flex flex-col gap-2.5"} role="group" aria-label="Choices">
          {t.choices.map((x, i) => {
            const on = picked === i;
            return demo ? (
              <button key={i} type="button" onClick={() => setState(i)} aria-pressed={on}
                className={`min-h-12 min-w-[72px] cursor-pointer rounded-xl border-[1.5px] px-3 font-display text-lg font-bold text-navy ${on ? (x.correct ? "border-green-600 bg-green-50" : "border-red-400 bg-red-50") : "border-line bg-white hover:border-blue"}`}>
                {x.label}
              </button>
            ) : (
              <AnswerChoice key={i} letter={"ABCDEF"[i]} state={on ? (x.correct ? "correct" : "incorrect") : "default"} onClick={() => setState(i)}>
                <Rich text={x.label} />
              </AnswerChoice>
            );
          })}
        </div>
        <p aria-live="polite" className={`rounded-xl p-3.5 text-[15px] leading-relaxed ${c ? (c.correct ? "bg-green-50" : "bg-red-50") : "bg-canvas text-slate-600"}`}>
          {c ? c.feedback : t.prompt ?? "Pick an answer. You can try more than one."}
        </p>
      </>
    );
  },
  Editor: ({ st, upd }) => (
    <>
      <label className={field}>Instruction<input value={s(st.prompt)} onChange={(e) => upd({ prompt: e.target.value })} className={inputCls} /></label>
      {arr<Data>(st.choices).map((c, i) => (
        <div key={i} className="flex flex-col gap-1 rounded-lg bg-slate-50 p-2">
          <div className="flex items-center gap-2">
            <label className="flex items-center gap-1 text-[12px] font-semibold"><input type="radio" name={`try-${s(st.title)}`} checked={!!c.correct} onChange={() => upd({ choices: arr<Data>(st.choices).map((y, j) => ({ ...y, correct: j === i })) })} className="accent-green-600" />Correct</label>
            <input value={s(c.label)} placeholder="Choice" onChange={(e) => upd({ choices: arr<Data>(st.choices).map((y, j) => (j === i ? { ...y, label: e.target.value } : y)) })} className={`${inputCls} flex-1`} />
            <button type="button" aria-label="Remove choice" onClick={() => upd({ choices: arr<Data>(st.choices).filter((_, j) => j !== i) })} className="p-1 text-slate"><X className="size-3.5" /></button>
          </div>
          <input value={s(c.feedback)} placeholder="Feedback after picking it" onChange={(e) => upd({ choices: arr<Data>(st.choices).map((y, j) => (j === i ? { ...y, feedback: e.target.value } : y)) })} className={`${inputCls} text-[12px]`} />
        </div>
      ))}
      <button type="button" onClick={() => upd({ choices: [...arr<Data>(st.choices), { label: "", correct: false, feedback: "" }] })} className="self-start text-[12px] font-semibold text-blue-deep">+ Add choice</button>
    </>
  ),
  Preview: function TryPreview({ st }) {
    const [picked, setPicked] = useState<number | null>(null);
    useEffect(() => setPicked(null), [st]);
    return (
      <>
        <p className="text-[14px] text-slate-600">{s(st.prompt)}</p>
        {arr<Data>(st.choices).map((c, i) => (
          <button key={i} type="button" onClick={() => setPicked(i)} className={`cursor-pointer rounded-xl border-2 bg-white px-3 py-2 text-left text-[14px] ${picked === i ? (c.correct ? "border-green-600" : "border-red-500") : "border-line"}`}><Rich text={s(c.label) || "(empty)"} /></button>
        ))}
        {picked !== null && <p className="rounded-lg bg-white p-2 text-[13px]"><Rich text={s(arr<Data>(st.choices)[picked]?.feedback) || "(no feedback)"} /></p>}
      </>
    );
  },
};
