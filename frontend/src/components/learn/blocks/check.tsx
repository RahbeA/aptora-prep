import type { CheckResult, CheckStep } from "../../../lib/courses";
import { courses } from "../../../lib/courses";
import { Ace, AceEngine } from "../../Ace";
import { AnswerChoice, type ChoiceState } from "../../ds/controls";
import { DataTable } from "../../ds/table";
import { field, inputCls } from "../../ops/ui";
import { Rich } from "../bits";
import type { BlockDef } from "./types";
import { s } from "./util";

type CheckState = { picked: number[]; result: CheckResult | null; busy: boolean };

export const check: BlockDef<CheckStep> = {
  kind: "check",
  name: "Knowledge check",
  titled: false,
  gates: true,
  template: { kind: "check", label: "Knowledge check", question: "" },
  // Graded on the server. state: the picks so far and the last result.
  Player: function CheckPlayer({ step, index, lesson, state: raw, setState, passed, onPassed }) {
    const state = raw as CheckState | undefined;
    const q = step.question;
    const r = state?.result;
    const passedBefore = passed && !r;
    const pick = async (choice: number) => {
      const cur = state ?? { picked: [], result: null, busy: false };
      if (cur.busy || passed || cur.picked.includes(choice)) return;
      setState({ ...cur, busy: true });
      try {
        const res = await courses.check(lesson.slug, index, choice);
        setState({ picked: [...cur.picked, choice], result: res, busy: false });
        if (res.correct) onPassed();
        setTimeout(() => AceEngine.emit(res.correct ? "correct" : "incorrect", { target: "check" }), 30);
      } catch {
        setState({ ...cur, busy: false });
      }
    };
    const choiceState = (i: number): ChoiceState => {
      if (!state?.picked.includes(i)) return "default";
      const lastPick = state.picked[state.picked.length - 1];
      return i === lastPick && r?.correct ? "correct" : "incorrect";
    };
    return (
      <>
        {q.passage && <p className="whitespace-pre-line font-passage text-lg leading-[1.85] text-slate-800"><Rich text={q.passage} mark="bg-transparent underline decoration-2 underline-offset-4 px-0" /></p>}
        {q.table && <DataTable table={q.table} />}
        <h1 className={`whitespace-pre-line text-[clamp(22px,2.6vw,28px)] font-bold leading-[1.35] ${q.math ? "tabular-nums" : ""}`}>{q.prompt}</h1>
        {passedBefore && <p className="rounded-xl bg-green-50 p-3.5 text-[15px]">You've already passed this check. Try it again if you like, or continue.</p>}
        <div className="flex flex-col gap-2.5" role="group" aria-label="Answer choices">
          {q.choices.map((t, i) => (
            <AnswerChoice key={i} letter={"ABCD"[i]} state={choiceState(i)} disabled={state?.busy || !!r?.correct} onClick={() => pick(i)}>
              <span className="text-[17px]">{t}</span>
            </AnswerChoice>
          ))}
        </div>
        {r && (
          <div aria-live="polite" className={`flex gap-3 rounded-xl p-4 text-[15px] leading-relaxed ${r.correct ? "bg-green-50" : "bg-red-50"}`}>
            <Ace mood={r.correct ? "happy" : "encouraging"} name="check" intro={r.correct ? "correct" : "incorrect"} track={false} className="size-10 shrink-0" />
            <span><strong>{r.correct ? "Correct." : "Not quite."}</strong> {r.correct ? r.explanation : `${r.feedback} Try again.`}</span>
          </div>
        )}
      </>
    );
  },
  Editor: ({ st, upd, lists }) => (
    <label className={field}>Question (a non-diagnostic question)<select value={s(st.question)} onChange={(e) => upd({ question: e.target.value })} className={inputCls}>
      <option value="">Choose…</option>{lists.checks.map((q) => <option key={q.key} value={q.key}>{q.key} · {q.label}</option>)}</select></label>
  ),
  Preview: ({ st, lists }) => (
    <p className="text-[14px]">Knowledge check: <strong>{lists.checks.find((q) => q.key === st.question)?.label ?? "(no question chosen)"}</strong></p>
  ),
};
