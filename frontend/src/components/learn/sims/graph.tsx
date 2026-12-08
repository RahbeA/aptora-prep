import { useState } from "react";
import { fmt } from "./num";
import { goalsOf, modesOf, num, Segmented, SimFrame, SimSlider, Stage, str } from "./frame";
import { curvePath, equation, GRAPH_MODES, GRAPH_START, graphTest, type GraphMode, type GraphState } from "./graph.math";
import type { EngineProps } from "./types";

const LABEL: Record<GraphMode, string> = { line: "Line", parabola: "Parabola" };
const X = (x: number) => 240 + x * 30;
const Y = (y: number) => 240 - y * 30;
const GRID = Array.from({ length: 15 }, (_, i) => (i + 1) * 30).map((v) => `M${v} 0V480M0 ${v}H480`).join("");

function startOf(c: Record<string, unknown>, modes: GraphMode[]): GraphState {
  const s = (c.start ?? {}) as Record<string, unknown>;
  const mode = modes.includes(s.mode as GraphMode) ? (s.mode as GraphMode) : modes[0];
  return { mode, m: num(s.m, GRAPH_START.m), b: num(s.b, GRAPH_START.b), a: num(s.a, GRAPH_START.a), h: num(s.h, GRAPH_START.h), k: num(s.k, GRAPH_START.k) };
}

/** Line (m, b) and parabola in vertex form (a, h, k), against target points. */
export default function GraphSim({ config, title, prompt }: EngineProps) {
  const modes = modesOf(GRAPH_MODES, config.modes);
  const goals = goalsOf(config.goals);
  const [s, setS] = useState(() => startOf(config, modes));
  const set = (p: Partial<GraphState>) => setS((o) => ({ ...o, ...p }));
  const targets = goals
    .filter((g) => Array.isArray(g.when.through) && (!g.when.mode || g.when.mode === s.mode))
    .map((g) => ({ p: g.when.through as [number, number], ok: graphTest(g.when, s) }));
  const sliders = s.mode === "line"
    ? [{ l: "m, the slope", k: "m" as const, min: -5, max: 5, step: 0.5 }, { l: "b, the y-intercept", k: "b" as const, min: -6, max: 6, step: 1 }]
    : [{ l: "a, how wide and which way", k: "a" as const, min: -3, max: 3, step: 0.5 }, { l: "h, left and right", k: "h" as const, min: -5, max: 5, step: 1 }, { l: "k, up and down", k: "k" as const, min: -6, max: 6, step: 1 }];
  const eq = equation(s);

  return (
    <SimFrame title={title} prompt={prompt} goals={goals} test={(w) => graphTest(w, s)} onReset={() => setS(startOf(config, modes))}
      win={str(config.win, s.mode === "line" ? "That's it. b is where the line crosses the y-axis, and m is how much it rises for each step right." : "h and k are the vertex. a sets how wide it opens and which way.")}
      visual={<>
        <Segmented label="Graph type" value={s.mode} onChange={(mode) => set({ mode })} options={modes.map((m) => ({ value: m, label: LABEL[m] }))} />
        <Stage className="max-w-[560px] self-center">
          <svg viewBox="0 0 480 480" role="img" aria-label={`Graph of ${eq}${targets.length ? ` with ${targets.length} target point${targets.length > 1 ? "s" : ""}` : ""}`} className="block h-auto w-full">
            <path d={GRID} stroke="#e8edf4" strokeWidth="1" fill="none" />
            <path d="M0 240H480M240 0V480" stroke="#101c38" strokeWidth="2" />
            {[-6, -4, -2, 2, 4, 6].map((n) => (
              <g key={n} fontSize="13" fill="#475569">
                <text x={X(n)} y={257} textAnchor="middle">{fmt(n)}</text>
                <text x={232} y={Y(n) + 5} textAnchor="end">{fmt(n)}</text>
              </g>
            ))}
            <path d={curvePath(s, 240, 240, 30)} stroke="#2563eb" strokeWidth="4" fill="none" strokeLinecap="round" />
            {targets.map(({ p, ok }, i) => {
              const t = `(${fmt(p[0])}, ${fmt(p[1])})`;
              const w = t.length * 7.6 + 16;
              const x = X(p[0]), y = Y(p[1]);
              const lx = Math.min(x + 18, 476 - w), ly = Math.max(4, y - 12);
              return (
                <g key={i}>
                  <circle cx={x} cy={y} r="11" fill={ok ? "#15803d" : "#fff"} stroke={ok ? "#15803d" : "#b45309"} strokeWidth="3" strokeDasharray={ok ? undefined : "5 4"} />
                  {ok && <path d={`M${x - 5} ${y}l4 4l7 -8`} stroke="#fff" strokeWidth="3" fill="none" strokeLinecap="round" strokeLinejoin="round" />}
                  <rect x={lx} y={ly} width={w} height="24" rx="7" fill="#fff" stroke={ok ? "#15803d" : "#b45309"} />
                  <text x={lx + w / 2} y={ly + 16.5} textAnchor="middle" fontSize="13" fontWeight="700" fill="#101c38">{t}</text>
                </g>
              );
            })}
          </svg>
        </Stage>
      </>}
      side={<>
        <div className="rounded-[14px] border border-[#dbeafe] bg-[#f0f6ff] px-4 py-3.5">
          <span className="text-[13px] font-semibold text-slate-600">{s.mode === "line" ? "y = mx + b" : "y = a(x − h)² + k"}</span>
          <p aria-live="polite" className="font-display text-[26px] font-extrabold leading-tight">{eq}</p>
        </div>
        <div className="flex flex-col gap-3">
          {sliders.map((k) => <SimSlider key={k.k} label={k.l} value={s[k.k]} min={k.min} max={k.max} step={k.step} onChange={(v) => set({ [k.k]: v })} />)}
        </div>
      </>}
    />
  );
}
