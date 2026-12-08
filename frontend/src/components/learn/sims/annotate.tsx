import { ArrowRightLeft, Flag, Quote, SearchCheck } from "lucide-react";
import { useState } from "react";
import { goalsOf, SimFrame, str } from "./frame";
import { annotateTest, PASSAGE, score, TAGS, toggle, type Marks, type Segment, type Tag } from "./annotate.math";
import type { EngineProps } from "./types";

const K: Record<Tag, { l: string; I: typeof Flag; c: string; bg: string }> = {
  claim: { l: "Claim", I: Flag, c: "#1d4ed8", bg: "#dbeafe" },
  evidence: { l: "Evidence", I: Quote, c: "#166534", bg: "#dcfce7" },
  transition: { l: "Transition", I: ArrowRightLeft, c: "#92400e", bg: "#fdecc8" },
};

function segmentsOf(c: Record<string, unknown>): Segment[] {
  const v = c.segments;
  return Array.isArray(v) && v.length >= 2 ? v.filter((x): x is Segment => !!x && typeof (x as Segment).t === "string") : PASSAGE;
}

/** Tag claim, evidence and transitions in a passage, then check. */
export default function AnnotateSim({ config, title, prompt }: EngineProps) {
  const goals = goalsOf(config.goals);
  const seg = segmentsOf(config);
  const [tool, setTool] = useState<Tag>("claim");
  const [m, setM] = useState<Marks>({});
  const [checked, setChecked] = useState(false);
  const sc = score(seg, m);
  const notes = sc.wrong.map((i) => seg[i].note).filter(Boolean);
  const detail = (w: Record<string, unknown>) => {
    const k = TAGS.find((t) => t in w);
    return k ? `${sc.found(k)} of ${sc.total(k)}` : "";
  };

  return (
    <SimFrame title={title} prompt={prompt} goals={goals} test={(w) => annotateTest(w, seg, m, checked)} detail={checked ? detail : undefined}
      onReset={() => { setM({}); setChecked(false); setTool("claim"); }}
      win={str(config.win, "One claim, the evidence for it, and the words that connect them. That is the whole argument.")}
      visual={<>
        <div role="group" aria-label="Tag to use" className="flex flex-wrap gap-2">
          {TAGS.map((k) => {
            const on = tool === k, T = K[k];
            return (
              <button key={k} type="button" onClick={() => setTool(k)} aria-pressed={on}
                className="inline-flex min-h-11 cursor-pointer items-center gap-2 rounded-xl border-2 px-3.5 text-[15px] font-semibold"
                style={{ borderColor: on ? T.c : "#cbd5e1", background: on ? T.c : "#fff", color: on ? "#fff" : T.c }}>
                <T.I className="size-[17px]" aria-hidden="true" />{T.l}
              </button>
            );
          })}
        </div>
        <div className="rounded-2xl border-[1.5px] border-slate-300 bg-white px-[26px] py-5 font-serif text-xl leading-[2.1] max-sm:px-3.5 max-sm:py-3 max-sm:text-lg">
          {seg.map((g, i) => {
            const k = m[i];
            const on = k !== undefined;
            const bad = checked && on && (g.tag ?? null) !== k;
            const tag = on ? (bad ? `✕ Not ${K[k].l.toLowerCase()}` : `${checked ? "✓ " : ""}${K[k].l}`) : "";
            return (
              <span key={i}>
                <label className="cursor-pointer rounded-md px-0.5 [box-decoration-break:clone] has-[:focus-visible]:outline-3 has-[:focus-visible]:outline-blue-600"
                  style={{ background: bad ? "#fee2e2" : on ? K[k].bg : "transparent", borderBottom: on ? `2px ${bad ? "dashed #dc2626" : `solid ${K[k].c}`}` : "2px solid transparent" }}>
                  <input type="checkbox" className="sr-only" checked={on} onChange={() => { setM(toggle(m, i, tool)); setChecked(false); }}
                    aria-label={`${g.t}${on ? `, marked ${K[k].l.toLowerCase()}` : ""}. Mark as ${K[tool].l.toLowerCase()}`} />
                  <span>{g.t}</span>
                  {tag && <span className="ml-1 whitespace-nowrap rounded px-1 align-middle font-sans text-xs font-bold" style={{ color: bad ? "#b91c1c" : K[k].c }}>{tag}</span>}
                </label>{" "}
              </span>
            );
          })}
        </div>
        {checked && !sc.all && (
          <p aria-live="polite" className="rounded-xl border border-amber-200 bg-amber-50 px-3.5 py-2.5 text-[15px] text-amber-900">
            {sc.wrong.length ? `${sc.wrong.length} ${sc.wrong.length === 1 ? "mark doesn't" : "marks don't"} fit. ` : ""}{notes.join(" ")}{notes.length ? " " : ""}{sc.left ? `${sc.left} still to find.` : ""}
          </p>
        )}
      </>}
      side={<>
        <p aria-live="polite" className="text-[15px] text-slate-700">Using the {K[tool].l} tag. Tap marked text again to clear it.</p>
        <button type="button" onClick={() => setChecked(true)} className="btn btn-primary min-h-[46px] self-start px-5 text-[15px]">
          <SearchCheck className="size-[17px]" aria-hidden="true" />Check my marks
        </button>
      </>}
    />
  );
}
