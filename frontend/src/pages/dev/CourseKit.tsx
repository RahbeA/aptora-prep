/**
 * Dev page: every question kind, new lesson block and simulator, from fixtures. Registered only in dev builds
 * (the fixtures carry answer keys for the example questions, so they never ship).
 * Regenerate the question fixtures from the example course with practice.public and practice.reveal.
 */
import { useState, type ComponentType, type ReactNode } from "react";
import { Link } from "react-router";
import { BLOCKS, type Data, type PlayerProps } from "../../components/learn/blocks/registry";
import type { Lesson } from "../../lib/courses";
import { QuestionView } from "../../components/learn/questions/QuestionView";
import { SimView } from "../../components/learn/blocks/sim";
import type { Lists } from "../../lib/ops";
import type { Confidence, PQuestion, QResponse, Reveal } from "../../lib/practice";
import { paths } from "../../routes";
import fixtures from "./courseKit.fixtures.json";

type QFix = { label: string; slug: string; q: PQuestion; right: QResponse; wrong: QResponse; revealRight: Reveal; revealWrong: Reveal };
const QUESTIONS = fixtures.questions as unknown as QFix[];
const BLOCK_STEPS = fixtures.blocks as unknown as Data[];
const SIM_STEPS = fixtures.sims as unknown as Data[];
const LISTS: Lists = { skills: [], domains: [], chapters: [], checks: [] };
const same = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b);

function Section({ id, title, sub, children }: { id: string; title: string; sub: string; children: ReactNode }) {
  return (
    <section aria-labelledby={id} className="flex flex-col gap-5">
      <div>
        <h2 id={id} className="text-[28px] font-extrabold tracking-[-0.02em]">{title}</h2>
        <p className="mt-1 max-w-[680px] text-slate">{sub}</p>
      </div>
      {children}
    </section>
  );
}

function Card({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="flex min-w-0 flex-col gap-3 rounded-2xl border border-line bg-white p-[clamp(14px,3vw,24px)]">
      <h3 className="text-sm font-bold uppercase tracking-wider text-blue-deep">{title}</h3>
      {children}
    </div>
  );
}

/** A kind you can answer. Submit marks it with the fixture's right or wrong reveal. */
function Live({ f }: { f: QFix }) {
  const [value, setValue] = useState<QResponse | null>(null);
  const [conf, setConf] = useState<Confidence | null>(null);
  const [reveal, setReveal] = useState<Reveal | null>(null);
  const submit = () => { if (value) setReveal(same(value, f.right) ? f.revealRight : { ...f.revealWrong, response: value }); };
  return (
    <div className="flex flex-col gap-4" data-kit={`live-${f.label}`} data-result={reveal ? (reveal.correct ? "right" : "wrong") : ""}>
      <QuestionView q={f.q} position="Try it" value={value} onChange={setValue} confidence={conf} onConfidence={setConf} reveal={reveal} onSubmit={submit} />
      <div className="flex flex-wrap gap-2.5">
        <button type="button" className="btn btn-primary min-h-11" disabled={!value || !!reveal} onClick={submit}>Submit</button>
        <button type="button" className="btn btn-secondary min-h-11" onClick={() => { setValue(null); setReveal(null); setConf(null); }}>Reset</button>
      </div>
    </div>
  );
}

type FixedState = "ready" | "chosen" | "confident" | "right" | "wrong" | "saving" | "error";

function Fixed({ f, state }: { f: QFix; state: FixedState }) {
  const value = state === "ready" ? null : state === "right" ? f.right : f.wrong;
  const reveal = state === "right" ? f.revealRight : state === "wrong" ? f.revealWrong : null;
  const conf = state === "ready" || state === "chosen" ? null : 2;
  return (
    <QuestionView q={f.q} value={value} onChange={() => undefined} confidence={conf} onConfidence={() => undefined} reveal={reveal}
      busy={state === "saving"} error={state === "error" ? "We couldn’t save that." : undefined} onRetry={state === "error" ? () => undefined : undefined} />
  );
}

/** Board states per engine, as config overrides. Each starts the engine fresh in that state. */
const SIM_STATES: Record<string, [label: string, config: Data][]> = {
  graph: [["Line, ready", { start: { mode: "line" } }], ["Line, solved", { start: { mode: "line", b: 2 } }], ["Parabola, ready", { start: { mode: "parabola" } }]],
  unit_circle: [["Unit circle", {}], ["Unit circle, 45°", { start: { mode: "circle", angle: 45 } }], ["Unit circle, 90°", { start: { mode: "circle", angle: 90 } }], ["Right triangle", { start: { mode: "triangle", angle: 35 } }]],
  geometry: [["Ready", {}], ["Right angle made", { start: { points: [[110, 340], [490, 340], [110, 80]] } }]],
  sentence_builder: [["Empty", {}], ["Fragment", { start: { tiles: ["S", "A"] } }], ["Comma splice", { start: { tiles: ["A", ",", "B", "."] } }], ["Complete sentence", { start: { tiles: ["S", "A", ",", "B", "."] } }]],
  passage_annotator: [["Ready", {}]],
  data_explorer: [["Bar chart, ready", {}], ["One low score", { values: [70, 78, 80, 86, 41] }], ["Mean equals median", { values: [70, 75, 80, 85, 90] }], ["Scatter view", { start: { mode: "scatter" } }]],
  number_line: [["Add and subtract, ready", {}], ["Moving left", { start: { mode: "add", start: 2, move: -5 } }], ["Inequality", { start: { mode: "inequality" } }], ["Absolute value", { start: { mode: "absolute" } }]],
  balance: [["Balanced, ready", {}], ["With balloons", { start: { problem: 2 } }]],
  percent_bar: [["Percent of a number", {}], ["Percent change", { start: { mode: "change", up: 20, down: -20 } }], ["Undo a change", { start: { mode: "change", up: 25, down: -20 } }], ["Ratio", { start: { mode: "ratio" } }]],
  function_machine: [["Run it", { start: { mode: "run" } }], ["Crack the rule", { start: { mode: "crack" } }]],
  shape: [["Rectangle", {}], ["Triangle", { start: { mode: "triangle" } }], ["Circle", { start: { mode: "circle" } }], ["Box", { start: { mode: "box" } }]],
};

function SimCard({ st }: { st: Data }) {
  const engine = String(st.engine);
  const states = SIM_STATES[engine] ?? [];
  const [pick, setPick] = useState(0);
  const base = (st.config ?? {}) as Data;
  const over = states[pick]?.[1] ?? {};
  const config: Data = { ...base, ...over, start: { ...((base.start ?? {}) as Data), ...((over.start ?? {}) as Data) } };
  return (
    <div className="flex min-w-0 flex-col gap-3" data-kit={`sim-${engine}`}>
      {states.length > 1 && (
        <div role="group" aria-label={`${engine.replaceAll("_", " ")} states`} className="flex flex-wrap gap-2">
          {states.map(([label], i) => (
            <button key={label} type="button" aria-pressed={i === pick} onClick={() => setPick(i)}
              className={`min-h-11 rounded-full border px-4 text-sm font-semibold ${i === pick ? "border-navy bg-navy text-white" : "border-line bg-white text-navy hover:border-blue"}`}>{label}</button>
          ))}
        </div>
      )}
      <SimView key={pick} engine={engine} config={config} title={String(st.title ?? "Simulator")} prompt={String(st.prompt ?? "")} />
    </div>
  );
}

/** Lesson block players that need nothing from the server, in the states their boards name. */
const KIT_LESSON = { slug: "course-kit-example", title: "Course kit", steps: [], unit: { slug: "course-kit", name: "Course kit" }, chapter: { slug: "course-kit", n: "1", name: "Course kit" } } as unknown as Lesson;
const byKind = (k: string) => BLOCK_STEPS.find((b) => b.kind === k) ?? {};
const PLAYERS: [title: string, step: Data][] = [
  ["Video · ready to play", { ...byKind("video"), video_id: "kit-demo", questions: [], watched: false }],
  ["Video · watched", { ...byKind("video"), video_id: "kit-demo", questions: [], watched: true }],
  ["Video · coming soon", { ...byKind("video"), video_id: "", questions: [], watched: false }],
  ["Trap spotlight · ready (checklist works here)", { ...byKind("trap"), trap_text: "Lost a negative sign", questions: [] }],
  ["Cheat sheet · all rules (examples toggle here)", byKind("cheatsheet")],
];

function KitPlayer({ step }: { step: Data }) {
  const def = BLOCKS[String(step.kind)];
  const [state, setState] = useState<unknown>(undefined);
  if (!def) return null;
  const Player = def.Player as ComponentType<PlayerProps<Data>>;
  return <Player step={step} index={0} lesson={KIT_LESSON} state={state} setState={setState} passed={false} onPassed={() => undefined} />;
}

function BlockEditor({ st }: { st: Data }) {
  const def = BLOCKS[String(st.kind)];
  const [data, setData] = useState<Data>(st);
  if (!def) return null;
  return <def.Editor st={data} upd={(p) => setData((d) => ({ ...d, ...p }))} lists={LISTS} />;
}

export default function CourseKit() {
  const [kind, setKind] = useState(QUESTIONS[0]?.label ?? "");
  const f = QUESTIONS.find((x) => x.label === kind) ?? QUESTIONS[0];
  return (
    <div className="min-h-svh bg-canvas">
      <meta name="robots" content="noindex" />
      <main className="mx-auto flex max-w-[1240px] flex-col gap-12 px-[clamp(20px,4vw,48px)] pb-24 pt-10">
        <div>
          <div className="flex flex-wrap gap-4 text-[13px] font-semibold text-blue-deep">
            <Link to={paths.designSystem}>Design system</Link><Link to={paths.states}>States</Link><Link to={paths.gameKit}>Game kit</Link>
          </div>
          <h1 className="mt-2 text-[clamp(32px,6vw,44px)] font-extrabold tracking-[-0.03em]">Course kit</h1>
          <p className="mt-2 max-w-[680px] leading-relaxed text-slate">Every question kind, lesson block and simulator, rendered from the real code with fixtures from the example course. Dev builds only.</p>
        </div>

        <Section id="kit-kinds" title="Question kinds" sub="Pick a kind. Try it live (keyboard focus, dragging and picking up happen there), then compare the fixed states from its board, plus saving and a failed save.">
          <div role="tablist" aria-label="Question kind" className="flex flex-wrap gap-2">
            {QUESTIONS.map((x) => (
              <button key={x.label} type="button" role="tab" aria-selected={x.label === kind} onClick={() => setKind(x.label)}
                className={`min-h-11 rounded-full border px-4 text-sm font-semibold ${x.label === kind ? "border-navy bg-navy text-white" : "border-line bg-white text-navy hover:border-blue"}`}>
                {x.label.replaceAll("_", " ")}
              </button>
            ))}
          </div>
          {f && (
            <div key={f.label} className="grid gap-4 min-[1000px]:grid-cols-2">
              <Card title="Live"><Live f={f} /></Card>
              <Card title="Ready"><Fixed f={f} state="ready" /></Card>
              <Card title="Answer chosen"><Fixed f={f} state="chosen" /></Card>
              <Card title="Confidence picked"><Fixed f={f} state="confident" /></Card>
              <Card title="Right"><Fixed f={f} state="right" /></Card>
              <Card title="Wrong, with the trap"><Fixed f={f} state="wrong" /></Card>
              <Card title="Saving, then a failed save"><Fixed f={f} state="saving" /><Fixed f={f} state="error" /></Card>
            </div>
          )}
        </Section>

        <Section id="kit-blocks" title="Lesson blocks" sub="Players that need no server, then each block as the admin preview shows it, and its editor. Cards, mastery and the practice questions run in the example lesson (course-kit-example).">
          <div className="grid gap-4 min-[1000px]:grid-cols-2">
            {PLAYERS.map(([title, st]) => <Card key={title} title={title}><KitPlayer step={st} /></Card>)}
          </div>
          {BLOCK_STEPS.map((st, i) => {
            const def = BLOCKS[String(st.kind)];
            if (!def) return null;
            return (
              <div key={i} className="grid gap-4 min-[1000px]:grid-cols-2">
                <Card title={`${def.name} · preview`}><def.Preview st={st} lists={LISTS} /></Card>
                <Card title={`${def.name} · editor`}><BlockEditor st={st} /></Card>
              </div>
            );
          })}
        </Section>

        <Section id="kit-sims" title="Simulators" sub="All eleven engines with the goals from course-kit-sims. Goals are sticky and never graded. The chips start each engine in a state named on its board; states that need a move (tipping, dragging, a doubled shape) are reached by using it.">
          {SIM_STEPS.map((st, i) => <SimCard key={i} st={st} />)}
        </Section>
      </main>
    </div>
  );
}
