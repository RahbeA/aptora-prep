import { Highlighter } from "lucide-react";
import { useId } from "react";
import { int, list, str, type KindDef, type KindProps } from "./types";

const sentences = (q: KindProps["q"]) => list(q.data.sentences).map(str);

/** The passage, as radio choices. Shown in its own reading panel beside the prompt. */
function Passage({ q, value, onChange, locked, reveal }: KindProps) {
  const name = useId();
  const picked = int(value?.sentence);
  const given = reveal ? int(reveal.response.sentence) : picked;
  const good = new Set(reveal ? list(reveal.solution?.sentences).map(int) : []);
  return (
    <fieldset className="m-0 min-w-0 max-w-[580px] border-0 p-0 font-passage text-lg leading-[1.75] text-slate-800 sm:text-xl">
      <legend className="sr-only">Passage sentences</legend>
      {sentences(q).map((t, i) => {
        const g = good.has(i);
        const b = !!reveal && i === given && !g;
        const on = !reveal && i === picked;
        const tag = g ? (i === given ? "✓ Your pick, best evidence" : "✓ Best evidence") : b ? "✕ Your pick" : on ? "Selected" : "";
        return (
          <label key={i} className={`py-2 max-sm:block ${locked ? "cursor-default" : "cursor-pointer"} [&:has(input:focus-visible)>span:first-of-type]:outline-[3px] [&:has(input:focus-visible)>span:first-of-type]:outline-blue-deep`}>
            <input type="radio" name={name} className="sr-only" checked={i === picked} disabled={locked && !reveal} readOnly={locked}
              onChange={() => !locked && onChange({ sentence: i })} />
            <span className={`rounded px-0.5 py-[3px] [box-decoration-break:clone] underline-offset-[5px] decoration-2 ${
              g ? "bg-green-100 underline decoration-green-700" : b ? "bg-red-100 underline decoration-dashed decoration-red-600" : on ? "bg-blue-100 underline decoration-blue-deep" : ""}`}>{t}</span>
            {tag && <span className={`ml-1.5 inline-block rounded-[7px] px-2 py-0.5 align-[2px] font-sans text-[13px] font-bold leading-normal text-white ${g ? "bg-green-700" : b ? "bg-red-600" : "bg-blue-deep"}`}>{tag}</span>}{" "}
          </label>
        );
      })}
    </fieldset>
  );
}

/** Under the prompt: what's picked, or how to pick. */
function Status({ q, value, reveal }: KindProps) {
  if (reveal) return null;
  const picked = int(value?.sentence);
  if (picked === null) return <p className="text-sm leading-normal text-slate-600">Choose one sentence in the passage. With a keyboard, use the up and down arrows.</p>;
  return (
    <p aria-live="polite" className="flex items-center gap-2 text-[15px] font-semibold text-blue-700">
      <Highlighter className="size-[18px]" aria-hidden="true" />Sentence {picked + 1} of {sentences(q).length} selected
    </p>
  );
}

export const highlight: KindDef = {
  kind: "highlight",
  kicker: "Highlight the evidence",
  Component: Status,
  Passage,
  ready: (v, q) => {
    const s = int(v?.sentence);
    return s !== null && s >= 0 && s < sentences(q).length;
  },
  showAnswer: true,
};
