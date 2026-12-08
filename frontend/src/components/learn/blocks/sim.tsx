import { Suspense } from "react";
import type { SimStep } from "../../../lib/courses";
import { field, inputCls } from "../../ops/ui";
import { ENGINES } from "../sims";
import { SimKicker } from "../sims/frame";
import { JsonEditor } from "./JsonEditor";
import type { BlockDef, Data } from "./types";
import { s, ta } from "./util";

/** One simulator, loaded on demand. Goals are checked here in the browser; nothing is graded. */
export function SimView({ engine, config, title, prompt }: { engine: string; config: Record<string, unknown>; title: string; prompt: string }) {
  const E = ENGINES[engine];
  if (!E) return <p className="rounded-xl bg-canvas p-4 text-slate-600">This simulator can't be shown in this version of the app. Continue to the next step.</p>;
  return (
    <Suspense fallback={<div role="status" className="grid min-h-[420px] place-items-center rounded-[20px] border border-line bg-white text-sm text-slate-500">Loading the simulator…</div>}>
      <E.load config={config} title={title} prompt={prompt} />
    </Suspense>
  );
}

const cfg = (v: unknown) => (v && typeof v === "object" && !Array.isArray(v) ? (v as Record<string, unknown>) : {});

export const sim: BlockDef<SimStep> = {
  kind: "sim",
  name: "Simulator",
  titled: true,
  gates: false,
  template: { kind: "sim", label: "Simulator", title: "", engine: "graph", prompt: "", config: { goals: [] } },
  // `key` restarts the engine when the student moves to another sim step.
  Player: ({ step, index }) => (
    <SimKicker.Provider value="">
      <SimView key={index} engine={step.engine} config={cfg(step.config)} title={step.title} prompt={step.prompt ?? ""} />
    </SimKicker.Provider>
  ),
  Editor: (p) => (
    <>
      <label className={field}>
        Engine
        <select value={s(p.st.engine)} onChange={(e) => p.upd({ engine: e.target.value })} className={inputCls}>
          {Object.entries(ENGINES).map(([k, e]) => <option key={k} value={k}>{e.name} ({k})</option>)}
        </select>
      </label>
      <label className={field}>
        Prompt
        <textarea rows={2} value={s(p.st.prompt)} onChange={(e) => p.upd({ prompt: e.target.value })} className={ta} />
      </label>
      <JsonEditor {...p} key={s(p.st.engine)} keys={["config"]} rows={14}
        label='Config: {"modes"?, "start"?, "goals": [{"text", "when": {...}}], "win"?} plus what the engine needs. docs/course-system.md lists each engine.' />
    </>
  ),
  Preview: ({ st }: { st: Data }) => <SimView engine={s(st.engine)} config={cfg(st.config)} title={s(st.title) || "Simulator"} prompt={s(st.prompt)} />,
};
