import { Check, X } from "lucide-react";
import { useRef, useState } from "react";
import type { DesmosStep } from "../../../lib/courses";
import { withRadicals } from "../../ds/prose";
import { field, inputCls } from "../../ops/ui";
import { DesmosInline, desmosAvailable, type DesmosCheck, type DesmosInlineHandle } from "../DesmosCalculator";
import { JsonEditor } from "./JsonEditor";
import type { BlockDef, Data } from "./types";
import { typedMatches } from "./desmos.math.ts";
import { s, ta } from "./util";

export { typedMatches };

function frameCheck(c: DesmosStep["check"]): DesmosCheck {
  if (c.type === "point") return { kind: "point", x: c.answer[0], y: c.answer[1], tol: c.tol };
  if (c.type === "value") return { kind: "value", equals: c.answer, tol: c.tol };
  return { kind: "expression", latex: c.answer, tol: c.tol };
}

type Result = "right" | "wrong" | null;

/** The activity: prompt, guided steps, the calculator with its preset, and a check of the student's graph
 * (or, for a point or a number, of what they type). Practice only: it never gates the lesson. */
export function DesmosActivity({ step, storageKey, initial, onResult }: {
  step: DesmosStep; storageKey: string; initial?: Result; onResult?: (r: Result) => void;
}) {
  const calc = useRef<DesmosInlineHandle | null>(null);
  const guide = Array.isArray(step.steps) ? step.steps : [];
  const [result, setResult] = useState<Result>(initial ?? null);
  const [busy, setBusy] = useState(false);
  const [typed, setTyped] = useState("");
  const live = desmosAvailable();
  const canType = step.check.type !== "expression";
  const finish = (r: Result) => {
    setResult(r);
    onResult?.(r);
  };
  const checkGraph = async () => {
    setBusy(true);
    finish((await calc.current?.check(frameCheck(step.check))) ? "right" : "wrong");
    setBusy(false);
  };
  const what = { point: "the point", value: "the number", expression: "the expression" }[step.check.type];
  return (
    <div className="flex flex-col gap-4" data-testid="desmos-step">
      <p className="text-[17px] font-medium leading-relaxed">{withRadicals(step.prompt)}</p>
      <ol className="flex list-decimal flex-col gap-1.5 pl-5 text-[15px] leading-relaxed">
        {guide.map((t, i) => <li key={i}>{withRadicals(t)}</li>)}
      </ol>
      {live ? (
        <DesmosInline storageKey={storageKey} handle={calc}
          preset={{ expressions: step.expressions, viewport: step.viewport }} />
      ) : (
        <p className="rounded-xl bg-canvas p-4 text-sm text-slate-600">The calculator isn't available right now.{canType ? " You can still work it out and type what you found below." : " Continue to the next step."}</p>
      )}
      <div className="flex flex-wrap items-end gap-2">
        {live && (
          <button type="button" className="btn btn-primary" onClick={() => void checkGraph()} disabled={busy} aria-busy={busy} data-testid="desmos-check">
            {busy ? "Checking…" : "Check my graph"}
          </button>
        )}
        {canType && (
          <form className="flex flex-wrap items-end gap-2" onSubmit={(e) => { e.preventDefault(); finish(typedMatches(step.check, typed) ? "right" : "wrong"); }}>
            <label className={`${field} w-48`}>
              {live ? `Or type ${what}` : `Type ${what}`}
              <input value={typed} onChange={(e) => setTyped(e.target.value)} className={inputCls} inputMode="decimal"
                placeholder={step.check.type === "point" ? "(x, y)" : "Number"} data-testid="desmos-typed" />
            </label>
            <button type="submit" className="btn btn-secondary" disabled={!typed.trim()}>Check</button>
          </form>
        )}
      </div>
      <div aria-live="polite">
        {result === "right" && (
          <p className="flex items-center gap-2 rounded-xl bg-green-50 p-3.5 text-sm font-semibold text-green-800" data-testid="desmos-right"><Check className="size-4" aria-hidden="true" />That's it.</p>
        )}
        {result === "wrong" && (
          <p className="flex items-center gap-2 rounded-xl bg-amber-50 p-3.5 text-sm text-amber-900" data-testid="desmos-wrong">
            <X className="size-4" aria-hidden="true" />Not yet. Go through the steps again{step.check.type === "point" ? ", then type the point or graph the lines that cross there" : ""}.
          </p>
        )}
      </div>
      {result && step.when_faster && <p className="rounded-xl bg-sky p-3.5 text-sm"><strong>When Desmos is faster: </strong>{withRadicals(step.when_faster)}</p>}
    </div>
  );
}

export const desmos: BlockDef<DesmosStep> = {
  kind: "desmos",
  name: "Desmos",
  titled: true,
  gates: false,
  template: { kind: "desmos", label: "Desmos", title: "", prompt: "", expressions: [], steps: [""], check: { type: "point", answer: [0, 0] }, when_faster: "" },
  Player: ({ step, index, lesson, state, setState }) => (
    <DesmosActivity key={index} step={step} storageKey={`aptora:desmos:lesson:${lesson.slug}:${index}`}
      initial={(state as Result) ?? null} onResult={(r) => setState(r)} />
  ),
  Editor: (p) => (
    <>
      <label className={field}>
        Prompt
        <textarea rows={2} value={s(p.st.prompt)} onChange={(e) => p.upd({ prompt: e.target.value })} className={ta} />
      </label>
      <JsonEditor {...p} keys={["expressions", "viewport", "steps", "check"]} rows={14}
        label='{"expressions": [{"latex"}], "viewport"?: {xmin, xmax, ymin, ymax}, "steps": [text], "check": {"type": point | value | expression, "answer", "tol"?}}' />
      <label className={field}>
        When Desmos is faster
        <textarea rows={2} value={s(p.st.when_faster)} onChange={(e) => p.upd({ when_faster: e.target.value })} className={ta} />
      </label>
    </>
  ),
  Preview: ({ st }: { st: Data }) => {
    const c = st.check as DesmosStep["check"] | undefined;
    if (!c || !["point", "value", "expression"].includes(c.type)) return <p className="text-sm text-slate">Add a check to preview this step.</p>;
    return <DesmosActivity step={st as unknown as DesmosStep} storageKey="aptora:desmos:preview" />;
  },
};
