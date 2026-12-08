import { Wrench } from "lucide-react";
import type { Box } from "../../../lib/courses";
import { BoxView } from "../bits";
import { Badge, MarkNote, useRadioKeys, type Mark } from "./parts";
import { int, list, obj, str, type KindDef, type KindProps } from "./types";

const steps = (q: KindProps["q"]) => list(q.data.steps).map((s) => ({ t: str(obj(s).t), m: str(obj(s).m) }));

function Spot({ q, value, onChange, locked, reveal }: KindProps) {
  const rows = steps(q);
  const picked = int(value?.step);
  const given = reveal ? int(reveal.response.step) : picked;
  const bad = reveal ? int(reveal.solution?.wrong_step) : null;
  const fix = reveal ? str(reveal.solution?.fix) : "";
  const pick = (i: number) => !locked && onChange({ step: i });
  const keys = useRadioKeys(rows.length, picked, pick, locked);
  const setup = obj(q.data.setup) as Box;
  return (
    <div className="flex flex-col gap-3">
      {Object.keys(setup).length > 0 && <BoxView box={setup} />}
      <ol role="radiogroup" aria-label="Solution lines" className="overflow-hidden rounded-2xl border-[1.5px] border-slate-300 bg-white">
        {rows.map((r, i) => {
          const isBad = i === bad;
          const mine = reveal && i === given && !isBad;
          const m: Mark = isBad ? "wrong" : mine ? "fine" : !reveal && i === picked ? "selected" : "none";
          const note = isBad ? (i === given ? "Mistake, your pick" : "Mistake") : mine ? "This line is fine" : m === "selected" ? "Selected" : "";
          return (
            <li key={i} className={`flex flex-wrap items-stretch ${i ? "border-t border-line" : ""} ${isBad ? "bg-red-50" : mine ? "bg-canvas" : m === "selected" ? "bg-sky" : ""}`}>
              <button type="button" role="radio" aria-checked={i === picked} aria-disabled={locked || undefined}
                ref={keys.ref(i)} tabIndex={keys.tabIndex(i)} onKeyDown={keys.onKeyDown(i)} onClick={() => pick(i)}
                className={`flex min-h-[60px] min-w-0 flex-[1_1_280px] items-center gap-3.5 px-4 py-2.5 text-left text-navy -outline-offset-[3px] ${locked ? "cursor-default" : "cursor-pointer"}`}>
                <Badge mark={isBad ? "wrong" : m === "selected" ? "selected" : "fine"} square>{i + 1}</Badge>
                <span className="flex min-w-0 flex-1 flex-col">
                  {r.t && r.m && <span className="text-[13px] text-slate-500">{r.t}</span>}
                  <span className={`font-display text-xl font-semibold tabular-nums ${isBad ? "line-through decoration-red-600 decoration-2" : ""}`}>{r.m || r.t}</span>
                </span>
                <MarkNote mark={isBad ? "wrong" : m}>{isBad ? <><span aria-hidden="true">✕ </span>{note}</> : mine ? <><span aria-hidden="true">✓ </span>{note}</> : note}</MarkNote>
              </button>
              {isBad && fix && (
                <div className="flex flex-[1_1_240px] items-center gap-2.5 bg-green-50 px-4 py-2.5 sm:border-l-[1.5px] sm:border-green-200">
                  <Wrench className="size-[18px] shrink-0 text-green-700" aria-hidden="true" />
                  <span className="flex flex-col">
                    <span className="text-[13px] font-semibold text-green-800">The fix</span>
                    <span className="font-display text-xl font-bold leading-snug tabular-nums">{fix}</span>
                  </span>
                </div>
              )}
            </li>
          );
        })}
      </ol>
    </div>
  );
}

export const spotMistake: KindDef = {
  kind: "spot_mistake",
  kicker: "Spot the mistake",
  Component: Spot,
  ready: (v, q) => {
    const s = int(v?.step);
    return s !== null && s >= 0 && s < steps(q).length;
  },
  head: (r) => (r.correct ? "You found it" : "Not that line"),
  showAnswer: true,
};
