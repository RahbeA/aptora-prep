import { CircleCheck, CircleDot, CircleHelp } from "lucide-react";
import type { Confidence as Conf } from "../../../lib/practice";
import { useRadioKeys } from "./parts";

const OPTS = [
  [1, "Guessing", CircleHelp],
  [2, "Fairly sure", CircleDot],
  [3, "Certain", CircleCheck],
] as const;

/** "How sure are you?" Optional, never blocks Submit. Sent as 1, 2 or 3. */
export function Confidence({ value, onChange }: { value: Conf | null; onChange: (v: Conf | null) => void }) {
  const idx = value === null ? null : value - 1;
  const keys = useRadioKeys(3, idx, (i) => onChange(OPTS[i][0]));
  return (
    <fieldset className="m-0 min-w-0 rounded-[14px] border border-blue-100 bg-sky px-4 pb-4 pt-3.5">
      <legend className="sr-only">How sure are you? Optional.</legend>
      <div aria-hidden="true" className="mb-2.5 flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
        <span className="font-display text-base font-bold">How sure are you?</span>
        <span className="text-[13px] text-slate-600">Optional. It's saved with your answer.</span>
      </div>
      <div role="radiogroup" aria-label="How sure are you?" className="grid grid-cols-3 gap-2">
        {OPTS.map(([v, label, Icon], i) => {
          const on = value === v;
          return (
            <button key={v} type="button" role="radio" aria-checked={on} ref={keys.ref(i)} tabIndex={keys.tabIndex(i)} onKeyDown={keys.onKeyDown(i)}
              onClick={() => onChange(on ? null : v)}
              className={`flex min-h-[60px] cursor-pointer flex-col items-center justify-center gap-[3px] whitespace-nowrap rounded-xl border-[1.5px] px-1 text-sm font-semibold sm:min-h-12 sm:flex-row sm:gap-1.5 ${
                on ? "border-blue-deep bg-blue-deep text-white" : "border-slate-300 bg-white text-navy hover:border-blue"}`}>
              <Icon className="size-[17px]" aria-hidden="true" />{label}
            </button>
          );
        })}
      </div>
    </fieldset>
  );
}

/** One true sentence about what the confidence means for this answer. Only for answers that were recorded. */
export function confidenceLine(conf: Conf | null, right: boolean) {
  if (!conf) return "";
  if (right) {
    return ["You were guessing, so this may not stick yet. A similar question soon will tell you.", "You were fairly sure, and you were right.", "You were certain, and you were right."][conf - 1];
  }
  return [
    "You were guessing. It's in your mistake review now, and the lesson is a good place to start.",
    "You were fairly sure. It's in your mistake review, so you'll get another go at it.",
    "You were certain, so this one is worth a careful look. It's in your mistake review.",
  ][conf - 1];
}
