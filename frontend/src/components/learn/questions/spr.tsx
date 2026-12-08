import { Check, X } from "lucide-react";
import { useId } from "react";
import { str, type KindDef, type KindProps } from "./types";

function Spr({ value, onChange, locked, reveal, onSubmit }: KindProps) {
  const id = useId();
  const text = reveal ? str(reveal.response.text) : str(value?.text);
  const state = reveal ? (reveal.correct ? "right" : "wrong") : "none";
  return (
    <div className="flex flex-col gap-2">
      <label htmlFor={id} className="text-[13px] font-semibold text-slate-600">Your answer</label>
      <div className="flex flex-wrap items-center gap-3">
        <input id={id} value={text} onChange={(e) => onChange({ text: e.target.value })} readOnly={locked} onKeyDown={(e) => { if (e.key === "Enter" && onSubmit) { e.preventDefault(); onSubmit(); } }} inputMode="decimal" maxLength={12}
          aria-describedby={`${id}-hint`} autoComplete="off"
          className={`h-14 w-[220px] max-w-full rounded-xl border-[1.5px] px-4 font-display text-[22px] font-bold tabular-nums outline-none focus-visible:ring-4 focus-visible:ring-blue/20 ${
            state === "right" ? "border-green-600 bg-green-50" : state === "wrong" ? "border-red-500 bg-red-50" : "border-slate-300 bg-white focus:border-blue-deep"}`} />
        {state === "right" && <span className="flex items-center gap-1 text-[13px] font-semibold text-green-700"><Check className="size-4" aria-hidden="true" />Correct</span>}
        {state === "wrong" && <span className="flex items-center gap-1 text-[13px] font-semibold text-red-700"><X className="size-4" aria-hidden="true" />Your answer</span>}
      </div>
      <span id={`${id}-hint`} className="text-[13px] text-slate-500">Enter a number, a fraction like 7/2, or a decimal.</span>
    </div>
  );
}

export const spr: KindDef = {
  kind: "spr",
  kicker: "",
  Component: Spr,
  ready: (v) => !!str(v?.text).trim(),
  showAnswer: true,
};
