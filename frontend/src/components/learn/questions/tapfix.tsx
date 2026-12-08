import { Info, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { useMinWidth } from "../bits";
import { int, list, obj, str, type KindDef, type KindProps } from "./types";

const read = (q: KindProps["q"]) => ({
  segments: list(q.data.segments).map(str),
  fixable: new Set(list(q.data.fixable).map(int).filter((x): x is number => x !== null)),
  options: (i: number) => list(obj(q.data.options)[String(i)]).map(str),
  hint: str(q.data.hint),
});

function Menu({ options, current, onPick, onClose, sheet }: { options: string[]; current: number | null; onPick: (i: number) => void; onClose: () => void; sheet: boolean }) {
  const first = useRef<HTMLButtonElement>(null);
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    first.current?.focus({ preventScroll: true });
    box.current?.scrollIntoView({ block: "nearest" }); // scroll-margin keeps it clear of the lesson footer
  }, []);
  return (
    <div ref={box} role="group" aria-label="Choose a fix" onKeyDown={(e) => e.key === "Escape" && onClose()}
      className={`z-10 flex scroll-mb-28 flex-col gap-2 rounded-[14px] border border-slate-300 bg-white p-3 font-sans shadow-[0_20px_40px_-18px_rgba(16,28,56,0.4)] ${sheet ? "relative w-full" : "absolute left-0 top-[calc(100%+12px)] w-[min(420px,80vw)]"}`}>
      <span aria-hidden="true" className="absolute -top-[7px] left-8 size-3 rotate-45 border-l border-t border-slate-300 bg-white" />
      <div className="flex items-center justify-between">
        <span className="text-sm font-semibold text-slate-600">Replace with</span>
        <button type="button" onClick={onClose} aria-label="Close" className="-my-1.5 -mr-1 grid size-11 cursor-pointer place-items-center rounded-xl text-navy"><X className="size-[17px]" aria-hidden="true" /></button>
      </div>
      <div className="grid grid-cols-2 gap-2">
        {options.map((t, i) => (
          <button key={i} ref={i === 0 ? first : undefined} type="button" aria-pressed={current === i} onClick={() => onPick(i)}
            className={`min-h-12 cursor-pointer rounded-[10px] border-[1.5px] px-3 py-1.5 text-left font-passage text-lg text-navy ${current === i ? "border-blue-deep bg-sky" : "border-slate-300 bg-white hover:border-blue"}`}>{t}</button>
        ))}
      </div>
    </div>
  );
}

function TapFix({ q, value, onChange, locked, reveal }: KindProps) {
  const d = read(q);
  const wide = useMinWidth(640);
  const [open, setOpen] = useState<number | null>(null);
  const [fine, setFine] = useState<number | null>(null);
  const seg = int((reveal ? reveal.response : value)?.segment);
  const opt = int((reveal ? reveal.response : value)?.option);
  const keySeg = reveal ? int(reveal.solution?.segment) : null;
  const keyOpt = reveal ? int(reveal.solution?.option) : null;
  const tap = (i: number) => {
    if (locked) return;
    if (d.fixable.has(i)) {
      setFine(null);
      setOpen(open === i ? null : i);
    } else {
      setOpen(null);
      setFine(i);
    }
  };
  const pick = (i: number, o: number) => {
    onChange({ segment: i, option: o });
    setOpen(null);
  };
  const menu = (i: number) => <Menu options={d.options(i)} current={seg === i ? opt : null} onPick={(o) => pick(i, o)} onClose={() => setOpen(null)} sheet={!wide} />;
  return (
    <div className={`flex flex-col gap-3.5 rounded-2xl border-[1.5px] border-slate-300 bg-[#fbfcfe] ${wide ? "p-6" : "px-3 py-3.5"}`}>
      <div className={`flex flex-wrap gap-x-1.5 gap-y-2 font-passage leading-snug text-slate-800 ${wide ? "text-2xl" : "text-[19px]"} ${open !== null && wide ? "pb-[150px]" : ""}`}>
        {d.segments.map((t, i) => {
          const mine = seg === i && opt !== null;
          const isKey = reveal && keySeg === i;
          const right = !!reveal && reveal.correct && mine;
          // After grading: the key part shows the right fix (with the student's own fix struck through if it differs).
          const shown = isKey && keyOpt !== null ? d.options(i)[keyOpt] : mine ? d.options(i)[opt] : t;
          const old = reveal && isKey && mine && !right ? d.options(i)[opt] : reveal && isKey && !mine ? t : "";
          const wrongHere = !!reveal && mine && !isKey;
          const tag = reveal ? (isKey ? (right ? "✓ Fixed" : "✓ The fix") : wrongHere ? "✕ Your fix" : "") : mine ? "Your fix" : "";
          const selected = open === i || mine;
          const fixable = d.fixable.has(i);
          return (
            <span key={i} className="relative inline-block">
              <button type="button" onClick={() => tap(i)} aria-pressed={selected} aria-expanded={fixable && !locked ? open === i : undefined}
                className={`min-h-12 rounded-[10px] border-b-2 px-2 py-1.5 text-left ${locked ? "cursor-default" : "cursor-pointer"} ${
                  isKey ? "border-solid border-green-700 bg-green-100" : wrongHere ? "border-solid border-red-600 bg-red-100" : selected ? "border-solid border-blue-deep bg-blue-100" : "border-dotted border-slate-500"}`}>
                {old && <s className="mr-2 text-red-700">{old}</s>}
                {shown}
                {tag && <span className={`ml-2 inline-block rounded-[7px] px-2 py-0.5 align-[2px] font-sans text-[13px] font-bold text-white ${isKey ? "bg-green-700" : wrongHere ? "bg-red-600" : "bg-blue-deep"}`}>{tag}</span>}
              </button>
              {open === i && wide && !locked && menu(i)}
            </span>
          );
        })}
      </div>
      {open !== null && !wide && !locked && menu(open)}
      {fine !== null && !locked && (
        <p aria-live="polite" className="flex items-start gap-2 text-[15px] leading-normal text-slate-700">
          <Info className="mt-0.5 size-[18px] shrink-0 text-blue-deep" aria-hidden="true" />
          <span>That part works. {d.hint || "Look for the part that breaks the sentence."}</span>
        </p>
      )}
    </div>
  );
}

export const tapFix: KindDef = {
  kind: "tap_fix",
  kicker: "Tap to fix",
  Component: TapFix,
  ready: (v) => int(v?.segment) !== null && int(v?.option) !== null,
  showAnswer: true,
};
