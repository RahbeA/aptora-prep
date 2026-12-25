import type { CheckResult, CheckStep } from "../../../lib/courses";
import { courses } from "../../../lib/courses";
import { ApiError } from "../../../lib/api";
import type { Confidence, QResponse } from "../../../lib/practice";
import { playSound } from "../../../lib/sound";
import { useAskAce } from "../../../pages/app/Practice";
import { FEATURE_TUTOR } from "../../../lib/features";
import { AceEngine } from "../../Ace";
import { field, inputCls } from "../../ops/ui";
import { keyResponse } from "../questions/keyResponse";
import { kindFor } from "../questions/registry";
import { QuestionView } from "../questions/QuestionView";
import type { BlockDef, PlayerProps } from "./types";
import { s } from "./util";

/** This step's scratch state, kept by the lesson while the student moves between steps. */
type CheckState = { value: QResponse | null; conf: Confidence | null; result: CheckResult | null; busy: boolean; error: string };
const EMPTY: CheckState = { value: null, conf: null, result: null, busy: false, error: "" };
const get = (raw: unknown) => (raw as CheckState | undefined) ?? EMPTY;

async function submit({ index, lesson, state, setState, onPassed }: PlayerProps<CheckStep>) {
  const cur = get(state);
  if (cur.busy || !cur.value) return;
  setState({ ...cur, busy: true, error: "" });
  try {
    const res = await courses.check(lesson.slug, index, cur.value, cur.conf);
    setState({ ...cur, busy: false, result: res, error: "" });
    playSound(res.correct ? "correct" : "wrong");
    if (res.correct) onPassed();
    setTimeout(() => AceEngine.emit(res.correct ? "correct" : "incorrect", { target: "check" }), 30);
  } catch (e) {
    setState({ ...cur, busy: false, error: e instanceof ApiError && e.status < 500 && e.status !== 0 ? e.message : "Couldn't save your answer. Check your connection." });
  }
}

/** After a miss the right answer is already marked and explained, and the miss is already recorded (only a
 *  first attempt counts). So one tap passes the check with that marked answer and moves on, instead of Retry
 *  and tapping it again. The server still grades it; if it can't be confirmed, the question resets as before. */
async function gotIt({ index, lesson, state, setState, passed, onPassed, next }: PlayerProps<CheckStep>) {
  const cur = get(state);
  if (cur.busy || !cur.result) return;
  if (passed) return next?.();
  const key = keyResponse(cur.result);
  if (!key) return setState({ ...EMPTY });
  setState({ ...cur, busy: true, error: "" });
  try {
    const res = await courses.check(lesson.slug, index, key, null);
    if (!res.correct) return setState({ ...EMPTY });
    setState({ ...cur, busy: false, error: "" });
    onPassed();
    next?.();
  } catch {
    setState({ ...cur, busy: false, error: "Couldn't save that. Check your connection." });
  }
}

export const check: BlockDef<CheckStep> = {
  kind: "check",
  name: "Knowledge check",
  titled: false,
  gates: true,
  template: { kind: "check", label: "Knowledge check", question: "" },
  // Graded on the server through the shared question player, so any question kind works here.
  Player: function CheckPlayer(props) {
    const { step, index, lesson, state: raw, setState, passed } = props;
    const st = get(raw);
    const ask = useAskAce();
    const q = step.question;
    const checks = lesson.steps.map((x, i) => [x.kind, i] as const).filter(([k]) => k === "check");
    const n = checks.findIndex(([, i]) => i === index) + 1;
    return (
      <>
        {passed && !st.result && (
          <p className="rounded-xl bg-green-50 p-3.5 text-[15px]">You've already passed this check. Try it again if you like, or continue.</p>
        )}
        <QuestionView q={q} position={checks.length > 1 ? `Check ${n} of ${checks.length}` : "Knowledge check"}
          value={st.value} onChange={(v) => setState({ ...st, value: v, error: "" })}
          confidence={st.conf} onConfidence={(c) => setState({ ...st, conf: c })}
          reveal={st.result} counted={st.result?.first ?? false} busy={st.busy}
          error={st.error} onRetry={() => void submit(props)} onAsk={FEATURE_TUTOR ? () => ask(q.id) : undefined} onSubmit={() => void submit(props)} />
      </>
    );
  },
  footer: (props) => {
    const st = get(props.state);
    if (!st.result) {
      if (props.passed && !st.value) return null; // passed before: Next works, Submit appears once they answer again
      return { primary: { label: "Submit answer", onClick: () => void submit(props), disabled: !kindFor(props.step.question.kind).ready(st.value, props.step.question), busy: st.busy } };
    }
    if (!st.result.correct) {
      // Typed answers aren't in the reveal in a gradable form, so those are still answered again.
      if (!keyResponse(st.result)) return { secondary: { label: "Retry", icon: "retry", onClick: () => props.setState({ ...EMPTY }) } };
      if (props.passed && !props.next) return null; // last step, already passed: the lesson's Finish button
      return { primary: { label: props.next ? "Got it, continue" : "Got it", onClick: () => void gotIt(props), busy: st.busy } };
    }
    return null;
  },
  Editor: ({ st, upd, lists }) => (
    <label className={field}>Question (a non-diagnostic question)<select value={s(st.question)} onChange={(e) => upd({ question: e.target.value })} className={inputCls}>
      <option value="">Choose…</option>{lists.checks.map((q) => <option key={q.key} value={q.key}>{q.key} · {q.label}</option>)}</select></label>
  ),
  Preview: ({ st, lists }) => (
    <p className="text-[14px]">Knowledge check: <strong>{lists.checks.find((q) => q.key === st.question)?.label ?? "(no question chosen)"}</strong></p>
  ),
};
