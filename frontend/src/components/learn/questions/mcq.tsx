import { int, type KindDef, type KindProps } from "./types";
import { Badge, MarkNote, tone, useRadioKeys, type Mark } from "./parts";

const LETTERS = "ABCDEFGH";

function Mcq({ q, value, onChange, locked, reveal }: KindProps) {
  const picked = int(value?.choice);
  const given = reveal ? int(reveal.response.choice) : picked;
  const pick = (i: number) => !locked && onChange({ choice: i });
  const keys = useRadioKeys(q.choices.length, picked, pick, locked);
  const mark = (i: number): Mark => {
    if (reveal) {
      if (i === reveal.answer) return "right";
      if (i === given) return "wrong";
      return "none";
    }
    return i === picked ? "selected" : "none";
  };
  const note = (i: number) => {
    const m = mark(i);
    if (m === "right") return i === given ? "Your answer, correct" : "Correct answer";
    if (m === "wrong") return "Your answer";
    if (m === "selected") return "Selected";
    return "";
  };
  return (
    <div role="radiogroup" aria-label="Answer choices" className="flex flex-col gap-2.5">
      {q.choices.map((c, i) => {
        const m = mark(i);
        return (
          <button key={i} type="button" role="radio" aria-checked={i === picked} aria-disabled={locked || undefined}
            ref={keys.ref(i)} tabIndex={keys.tabIndex(i)} onKeyDown={keys.onKeyDown(i)} onClick={() => pick(i)}
            className={`flex min-h-[60px] w-full items-center gap-3.5 rounded-xl border-[1.5px] px-4 py-3 text-left text-[17px] text-navy ${tone(m)} ${locked ? "cursor-default" : "cursor-pointer hover:border-blue"}`}>
            <Badge mark={m}>{LETTERS[i]}</Badge>
            <span className={`min-w-0 flex-1 ${q.math ? "tabular-nums" : ""}`}>{c}</span>
            <MarkNote mark={m}>{note(i)}</MarkNote>
          </button>
        );
      })}
    </div>
  );
}

export const mcq: KindDef = {
  kind: "mcq",
  kicker: "",
  Component: Mcq,
  ready: (v, q) => {
    const c = int(v?.choice);
    return c !== null && c >= 0 && c < q.choices.length;
  },
  showAnswer: true,
};
