import { EyeOff, Eye, Printer } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router";
import type { Box, CheatsheetStep, SheetItem, SheetSection } from "../../../lib/courses";
import { BoxView, Rich } from "../bits";
import { JsonEditor } from "./JsonEditor";
import type { BlockDef, Data } from "./types";
import { arr, s } from "./util";

type Rule = { t: string; d: string; ex: string | Box | null; box: Box | null };

/** One item, whatever its shape: a plain string, a Box, or {t, d, ex}. */
export function ruleOf(it: SheetItem): Rule {
  if (typeof it === "string") return { t: "", d: it, ex: null, box: null };
  if (it.t) return { t: it.t, d: it.d ?? "", ex: it.ex ?? null, box: null };
  return { t: "", d: "", ex: null, box: it };
}

function Example({ ex, hidden, print }: { ex: string | Box; hidden: boolean; print?: boolean }) {
  if (hidden) return <span className="rounded-lg border border-dashed border-slate-300 px-3 py-2 text-[13px] text-slate-500">Example hidden</span>;
  if (typeof ex === "string") {
    const parts = ex.split(/\s*→\s*/);
    return (
      <span className={`font-display font-bold tabular-nums text-navy ${print ? "flex flex-col text-[11pt] leading-snug" : "block rounded-lg bg-canvas px-3 py-2 text-[15px]"}`}>
        {print ? parts.map((p, i) => <span key={i}>{p}</span>) : ex}
      </span>
    );
  }
  return <BoxView box={ex} tone="soft" />;
}

/** The sheet on screen: numbered rules in two columns, then any headed sections as a row of cases. */
export function Sheet({ sections, hideExamples }: { sections: SheetSection[]; hideExamples: boolean }) {
  let n = 0;
  return (
    <div className="flex flex-col">
      {sections.map((sec, si) => {
        const rules = sec.items.map(ruleOf);
        if (sec.heading) {
          return (
            <section key={si} className="flex flex-col gap-3 border-t border-line p-4 sm:p-5">
              <h3 className="font-display text-lg font-bold">{sec.heading}</h3>
              <div className="grid gap-3 sm:grid-cols-[repeat(auto-fit,minmax(180px,1fr))]">
                {rules.map((r, i) => (
                  <div key={i} className="flex flex-col gap-1.5 rounded-xl border border-line p-3.5">
                    {r.t && <span className="font-bold">{r.t}</span>}
                    {r.d && <span className="text-[14px] text-slate-600"><Rich text={r.d} /></span>}
                    {r.ex && <Example ex={r.ex} hidden={hideExamples} />}
                    {r.box && <BoxView box={r.box} />}
                  </div>
                ))}
              </div>
            </section>
          );
        }
        return (
          <ol key={si} className="grid sm:grid-cols-2">
            {rules.map((r, i) => {
              if (r.t) n += 1;
              return (
                <li key={i} className="flex min-w-0 flex-col gap-2 border-t border-line p-4 sm:p-5 sm:odd:border-r">
                  {r.t && (
                    <span className="flex items-center gap-2.5 font-bold">
                      <span aria-hidden="true" className="grid size-6 shrink-0 place-items-center rounded-md bg-sky text-[13px] text-blue-deep">{n}</span>{r.t}
                    </span>
                  )}
                  {r.d && <span className="text-[15px] leading-relaxed text-slate-700"><Rich text={r.d} /></span>}
                  {r.ex && <Example ex={r.ex} hidden={hideExamples} />}
                  {r.box && <BoxView box={r.box} />}
                </li>
              );
            })}
          </ol>
        );
      })}
    </div>
  );
}

/** The sheet for paper: rows of rule and example, sized to fit one page. Used by the print pages. */
export function PrintSheet({ kicker, title, sections }: { kicker: string; title: string; sections: SheetSection[] }) {
  let n = 0;
  return (
    <article className="print-sheet mx-auto flex w-full max-w-[720px] flex-col gap-3 bg-white text-navy [break-inside:avoid]">
      <header className="flex items-end justify-between gap-4 border-b-2 border-navy pb-2">
        <div className="min-w-0">
          <p className="text-[9pt] font-bold text-blue-deep">{kicker}</p>
          <h1 className="font-display text-[18pt] font-extrabold leading-tight">{title}</h1>
        </div>
        <span className="font-display text-[12pt] font-bold">Aptora</span>
      </header>
      {sections.map((sec, si) => {
        const rules = sec.items.map(ruleOf);
        if (sec.heading) {
          return (
            <section key={si} className="flex flex-col gap-1.5 [break-inside:avoid]">
              <h2 className="font-display text-[12pt] font-bold">{sec.heading}</h2>
              <div className="grid grid-cols-[repeat(auto-fit,minmax(140px,1fr))] border border-slate-400">
                {rules.map((r, i) => (
                  <div key={i} className="flex flex-col gap-0.5 border-slate-400 p-2 text-[9.5pt] [&:not(:last-child)]:border-r">
                    {r.t && <strong>{r.t}</strong>}
                    {r.d && <span>{r.d}</span>}
                    {r.ex && <Example ex={r.ex} hidden={false} print />}
                  </div>
                ))}
              </div>
            </section>
          );
        }
        return (
          <ol key={si} className="flex flex-col">
            {rules.map((r, i) => {
              if (r.t) n += 1;
              return (
                <li key={i} className="grid grid-cols-[18px_minmax(0,1fr)_minmax(0,0.8fr)] gap-x-3 border-b border-slate-300 py-1.5 text-[9.5pt] [break-inside:avoid]">
                  <span className="font-bold">{r.t ? n : ""}</span>
                  <span>{r.t && <strong className="block">{r.t}</strong>}{r.d}{r.box && <BoxView box={r.box} />}</span>
                  <span>{r.ex && <Example ex={r.ex} hidden={false} print />}</span>
                </li>
              );
            })}
          </ol>
        );
      })}
    </article>
  );
}

function Player({ step, index, lesson }: { step: CheatsheetStep; index: number; lesson: { slug: string; unit: { slug: string; name: string } } }) {
  const [hide, setHide] = useState(false);
  const btn = "flex min-h-11 cursor-pointer items-center gap-2 rounded-xl px-4 text-[15px] font-bold focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-blue-deep";
  return (
    <div className="overflow-hidden rounded-2xl border border-line bg-white">
      <div className="flex flex-wrap items-start justify-between gap-3 p-4 sm:p-5">
        <div className="min-w-0">
          <span className="text-[12px] font-bold uppercase tracking-[0.06em] text-blue-deep">Cheat sheet · {lesson.unit.name}</span>
          <h1 className="font-display text-[clamp(22px,2.6vw,28px)] font-extrabold leading-tight">{step.title}</h1>
          <p className="text-[13px] text-slate-500">{hide ? "Examples hidden. Say each one before you show it." : <Link to={`/app/units/${lesson.unit.slug}/cheatsheet`} className="underline underline-offset-2">Every cheat sheet in this unit</Link>}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button type="button" aria-pressed={hide} onClick={() => setHide(!hide)} className={`${btn} border border-slate-300 bg-white text-navy`}>
            {hide ? <Eye className="size-4" aria-hidden="true" /> : <EyeOff className="size-4" aria-hidden="true" />}{hide ? "Show examples" : "Hide examples"}
          </button>
          <Link to={`/app/lessons/${lesson.slug}/cheatsheet/${index}`} className={`${btn} bg-blue-deep text-white`}>
            <Printer className="size-4" aria-hidden="true" />Print
          </Link>
        </div>
      </div>
      <Sheet sections={step.sections} hideExamples={hide} />
    </div>
  );
}

export const cheatsheet: BlockDef<CheatsheetStep> = {
  kind: "cheatsheet",
  name: "Cheat sheet",
  titled: true,
  gates: false,
  template: { kind: "cheatsheet", label: "Cheat sheet", title: "", sections: [{ items: [{ t: "", d: "", ex: "" }] }] },
  Player: ({ step, index, lesson }) => <Player step={step} index={index} lesson={lesson} />,
  Editor: (p) => (
    <JsonEditor {...p} keys={["sections"]} rows={16}
      label='Sections: [{"heading"?, "items": ["text" or {"t": rule, "d": detail, "ex": example} or a box]}]. A section with a heading prints as a row of cases.' />
  ),
  Preview: ({ st }) => <Sheet sections={arr<Data>(st.sections).map((x) => ({ heading: s(x.heading) || undefined, items: arr<SheetItem>(x.items) }))} hideExamples={false} />,
};
