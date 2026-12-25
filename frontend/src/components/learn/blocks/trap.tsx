import { Check, TriangleAlert, X } from "lucide-react";
import { useRef } from "react";
import { courses, type TrapLine, type TrapStep } from "../../../lib/courses";
import { Ace } from "../../Ace";
import { field, inputCls } from "../../ops/ui";
import { MiniCheck } from "../questions/MiniCheck";
import { JsonEditor } from "./JsonEditor";
import type { BlockDef, Data } from "./types";
import { arr, s, ta } from "./util";

function Work({ lines, bad, tone }: { lines: TrapLine[]; bad?: number; tone: "trap" | "fix" }) {
  const trap = tone === "trap";
  return (
    <section aria-label={trap ? "The trap" : "The fix"}
      className={`flex min-w-0 flex-col overflow-hidden rounded-2xl border ${trap ? "border-red-200" : "border-green-200"}`}>
      <h3 className={`flex items-center gap-2 px-4 py-2.5 text-[15px] font-bold ${trap ? "bg-red-50 text-red-800" : "bg-green-50 text-green-800"}`}>
        {trap ? <X className="size-4" aria-hidden="true" /> : <Check className="size-4" aria-hidden="true" />}{trap ? "The trap" : "The fix"}
      </h3>
      <ol className="flex flex-col gap-1 p-2.5">
        {lines.map((l, i) => {
          const hot = i === bad;
          return (
            <li key={i} className={`grid grid-cols-[minmax(0,auto)_1fr] items-baseline gap-x-4 gap-y-0.5 rounded-lg px-2.5 py-2 max-[420px]:grid-cols-1 ${hot ? (trap ? "bg-red-100" : "bg-green-100") : ""}`}>
              <span className="font-display text-[17px] font-bold tabular-nums text-navy">{l.m}</span>
              {l.note && <span className={`text-[14px] ${hot ? (trap ? "font-semibold text-red-800" : "font-semibold text-green-800") : "text-slate-600"}`}>{hot && <span className="sr-only">{trap ? "Mistake: " : "Fixed: "}</span>}{l.note}</span>}
            </li>
          );
        })}
      </ol>
    </section>
  );
}

function Player({ step: t, index, lesson, state, setState }: { step: TrapStep; index: number; lesson: { slug: string }; state: unknown; setState: (v: unknown) => void }) {
  const ticked = new Set(Array.isArray(state) ? (state as number[]) : []);
  const toggle = (i: number) => {
    const next = new Set(ticked);
    if (next.has(i)) next.delete(i);
    else next.add(i);
    setState([...next]);
  };
  // After "Got it" on a missed question, bring the next of the pair into view (on a phone it sits below).
  const pair = useRef<HTMLDivElement>(null);
  const toNext = (j: number) => {
    const el = pair.current?.children[j + 1];
    if (!(el instanceof HTMLElement)) return;
    el.scrollIntoView({ behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
    el.querySelector<HTMLElement>("button, input, [tabindex]")?.focus({ preventScroll: true });
  };
  return (
    <>
      <div className="overflow-hidden rounded-2xl border border-line bg-white">
        <div className="flex items-start gap-3 bg-amber-50 p-4 sm:p-5">
          <Ace skin="student" mood="thinking" track={false} interactive={false} className="size-12 shrink-0" />
          <div className="min-w-0">
            <span className="flex items-center gap-1.5 text-[12px] font-bold uppercase tracking-[0.06em] text-amber-900"><TriangleAlert className="size-3.5" aria-hidden="true" />Trap spotlight</span>
            <h1 className="font-display text-[clamp(22px,2.6vw,28px)] font-extrabold leading-tight">{t.title}</h1>
            <p className="mt-1 text-[15px] leading-relaxed text-slate-700">{t.body}</p>
          </div>
        </div>
        {(t.wrong?.length || t.right?.length) ? (
          <div className="grid gap-3 p-3 sm:p-4 min-[700px]:grid-cols-2">
            {t.wrong?.length ? <Work lines={t.wrong} bad={t.bad} tone="trap" /> : null}
            {t.right?.length ? <Work lines={t.right} bad={t.bad} tone="fix" /> : null}
          </div>
        ) : null}
      </div>
      <section className="flex flex-col gap-2">
        <h2 className="font-display text-lg font-bold">Fix it in {t.fix.length === 3 ? "three" : t.fix.length} steps</h2>
        <ul className="flex flex-col gap-2">
          {t.fix.map((f, i) => {
            const on = ticked.has(i);
            const lead = typeof f === "string" ? "" : f.t;
            const rest = typeof f === "string" ? f : f.d ?? "";
            return (
              <li key={i}>
                <label className={`flex min-h-11 cursor-pointer items-start gap-3 rounded-xl border px-3.5 py-3 text-[15px] leading-relaxed [&:has(input:focus-visible)]:outline-[3px] [&:has(input:focus-visible)]:outline-blue-deep ${on ? "border-green-300 bg-green-50" : "border-line bg-white"}`}>
                  <input type="checkbox" checked={on} onChange={() => toggle(i)} className="mt-1 size-[18px] shrink-0 accent-green-700" />
                  <span>{lead && <strong className="font-bold">{lead} </strong>}{rest}</span>
                </label>
              </li>
            );
          })}
        </ul>
      </section>
      {t.questions.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="font-display text-lg font-bold">Try two</h2>
          <div ref={pair} className="grid gap-3 min-[900px]:grid-cols-2">
            {t.questions.map((q, j) => (
              <MiniCheck key={q.id} q={q} kicker={`Question ${j + 1} of ${t.questions.length}`}
                grade={(r) => courses.check(lesson.slug, index, r, null, j)} onDone={() => toNext(j)} />
            ))}
          </div>
        </section>
      )}
    </>
  );
}

export const trap: BlockDef<TrapStep> = {
  kind: "trap",
  name: "Trap spotlight",
  titled: true,
  gates: false,
  template: { kind: "trap", label: "Trap spotlight", title: "", code: "", body: "", wrong: [], right: [], fix: [""] },
  Player: (p) => <Player step={p.step} index={p.index} lesson={p.lesson} state={p.state} setState={p.setState} />,
  Editor: ({ st, upd, lists }) => (
    <>
      <label className={field}>Trap code (from the shared list)<input value={s(st.code)} onChange={(e) => upd({ code: e.target.value.trim() })} className={`${inputCls} font-mono`} /></label>
      <label className={field}>What the trap is<textarea rows={2} value={s(st.body)} onChange={(e) => upd({ body: e.target.value })} className={ta} /></label>
      <JsonEditor st={st} upd={upd} lists={lists} keys={["wrong", "right", "bad", "fix", "examples"]}
        label='Wrong and right work [{"m", "note"}], bad (index of the slip), fix checklist, examples (question slugs; leave out to use bank questions with this trap)' rows={14} />
    </>
  ),
  Preview: ({ st }) => (
    <div className="flex flex-col gap-1.5 text-[14px]">
      <p className="font-semibold">Trap: {s(st.code) || "no code yet"}</p>
      <p className="text-slate-600">{s(st.body)}</p>
      {arr<Data | string>(st.fix).map((f, i) => <p key={i} className="text-slate-600">☐ {typeof f === "string" ? f : `${s(f.t)} ${s(f.d)}`}</p>)}
    </div>
  ),
};
