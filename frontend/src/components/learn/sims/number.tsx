import { useRef, useState } from "react";
import { Ace } from "../../Ace";
import { fmt } from "./num";
import { goalsOf, modesOf, num, Segmented, SimFrame, SimSlider, str, useNarrow, useSvgDrag } from "./frame";
import { fitMove, NUMBER_MODES, NUMBER_START, numberReport, numberTest, OP_SHOW, OP_WORDS, OPS, sentence, type NumberMode, type NumberState, type Op } from "./number.math";
import type { EngineProps } from "./types";

function startOf(c: Record<string, unknown>, modes: NumberMode[]): NumberState {
  const s = (c.start ?? {}) as Record<string, unknown>;
  const N = NUMBER_START;
  return {
    mode: modes.includes(s.mode as NumberMode) ? (s.mode as NumberMode) : modes[0],
    start: num(s.start, N.start), move: num(s.move, N.move), op: OPS.includes(s.op as Op) ? (s.op as Op) : N.op,
    edge: num(s.edge, N.edge), test: num(s.test, N.test), center: num(s.center, N.center), distance: num(s.distance, N.distance),
  };
}

/** Add and subtract as moves, inequalities with open and closed dots, absolute value as distance. */
export default function NumberSim({ config, title, prompt }: EngineProps) {
  const goals = goalsOf(config.goals);
  const modes = modesOf(NUMBER_MODES, config.modes);
  const [s, setS] = useState(() => startOf(config, modes));
  const set = (p: Partial<NumberState>) => setS((o) => ({ ...o, ...p }));
  const [box, ph] = useNarrow<HTMLDivElement>();
  const r = numberReport(s);
  const { eq, note } = sentence(s);
  const VW = ph ? 400 : 760, u = ph ? 17.6 : 34, X = (n: number) => VW / 2 + n * u;
  const add = s.mode === "add", ineq = s.mode === "inequality", abs = s.mode === "absolute";
  const b = r.move, end = r.end, dir = Math.sign(b);
  const lo = s.center - s.distance, hi = s.center + s.distance;
  const hot = add ? [s.start, end] : ineq ? [s.edge, s.test] : [lo, s.center, hi];
  const me = add ? end : ineq ? s.test : s.center;
  const grab = useRef<string | null>(null);
  const at = (x: number) => Math.max(-10, Math.min(10, Math.round((x - VW / 2) / u)));
  const move = (x: number) => {
    const n = at(x);
    if (add) set(grab.current === "a" ? { start: n } : { move: n - s.start });
    else if (ineq) set(grab.current === "t" ? { test: n } : { edge: Math.max(-8, Math.min(8, n)) });
    else if (grab.current === "c") set({ center: Math.max(-5, Math.min(5, n)) });
    else set({ distance: Math.min(5, Math.abs(n - s.center)) });
  };
  const drag = useSvgDrag(VW, 340, ([x]) => {
    const n = at(x);
    grab.current = add ? (Math.abs(n - s.start) < Math.abs(n - end) ? "a" : "b") : ineq ? (Math.abs(n - s.test) < Math.abs(n - s.edge) ? "t" : "k") : Math.abs(n - s.center) <= 1 ? "c" : "d";
    move(x);
    return true;
  }, ([x]) => move(x));
  const ticks = Array.from({ length: 21 }, (_, i) => i - 10).filter((n) =>
    ph ? n % 5 === 0 || (hot.includes(n) && ![-10, -5, 0, 5, 10].some((z) => Math.abs(z - n) === 1)) : (n % 2 === 0 && !hot.some((h) => Math.abs(h - n) === 1)) || hot.includes(n));
  const hops = add ? Array.from({ length: Math.abs(b) }, (_, i) => { const x = X(s.start + i * dir), y = X(s.start + (i + 1) * dir); return `M${x} 222Q${(x + y) / 2} ${ph ? 196 : 180} ${y} 222`; }) : [];
  const S = ph ? 84 : 112;
  const allMet = goals.length > 0 && goals.every((g) => numberTest(g.when, s));
  const sliders = add
    ? [<SimSlider key="a" label="Start" value={s.start} min={-10} max={10} onChange={(v) => set({ start: v, move: fitMove(v, s.move) })} />,
       <SimSlider key="b" label="Move" value={b} min={-10 - s.start} max={10 - s.start} onChange={(v) => set({ move: v })} show={(v) => (v > 0 ? "+" : "") + fmt(v)} />]
    : ineq
      ? [<SimSlider key="k" label="Edge of the shading" value={s.edge} min={-8} max={8} onChange={(v) => set({ edge: v })} />,
         <SimSlider key="t" label="Test a number" value={s.test} min={-10} max={10} onChange={(v) => set({ test: v })} />]
      : [<SimSlider key="c" label="Center" value={s.center} min={-5} max={5} onChange={(v) => set({ center: v })} />,
         <SimSlider key="d" label="Distance" value={s.distance} min={0} max={5} onChange={(v) => set({ distance: v })} />];

  return (
    <SimFrame title={title} prompt={prompt} goals={goals} test={(w) => numberTest(w, s)} onReset={() => setS(startOf(config, modes))}
      win={str(config.win, add ? "Adding a negative is the same as moving left." : ineq ? "A closed circle means the number counts. An open one means it doesn't." : "Absolute value is distance, and you can go that far in two directions.")}
      visual={<>
        <Segmented label="Mode" value={s.mode} onChange={(mode) => set({ mode })}
          options={modes.map((m) => ({ value: m, label: m === "add" ? (ph ? "Add" : "Add and subtract") : m === "inequality" ? "Inequality" : "Absolute value" }))} />
        <div ref={box} className="relative overflow-hidden rounded-2xl border-[1.5px] border-slate-300 bg-white">
          <svg {...drag} viewBox={`0 0 ${VW} 340`} role="img" aria-label={`Number line from −10 to 10. ${eq}. ${note}.`} className="block h-auto w-full cursor-ew-resize touch-none select-none">
            <path d={`M0 236V170Q${VW * 0.2} 110 ${VW * 0.42} 176T${VW * 0.78} 160T${VW} 170V236Z`} fill="#d3e7fb" />
            <rect x="0" y="236" width={VW} height="104" fill="#fff" />
            {ineq && <line x1={s.op === "<" || s.op === "<=" ? 14 : X(s.edge)} x2={s.op === "<" || s.op === "<=" ? X(s.edge) : VW - 14} y1="236" y2="236" stroke="#2563eb" strokeWidth="16" />}
            <line x1="6" x2={VW - 6} y1="236" y2="236" stroke="#101c38" strokeWidth="4" />
            <path d={`M2 236l14 -8v16zM${VW - 2} 236l-14 -8v16z`} fill="#101c38" />
            <path d={Array.from({ length: 21 }, (_, i) => { const h = (i - 10) % 5 === 0 ? 12 : 7; return `M${X(i - 10)} ${236 - h}V${236 + h}`; }).join("")} stroke="#101c38" strokeWidth="2.5" />
            {ticks.map((n) => <text key={n} x={X(n)} y="276" textAnchor="middle" fontSize="17" fontWeight={hot.includes(n) ? 800 : 500} fill={hot.includes(n) ? "#1d4ed8" : "#475569"} className="font-display">{fmt(n)}</text>)}
            {hops.map((d, i) => <path key={i} d={d} fill="none" stroke={b > 0 ? "#2563eb" : "#b45309"} strokeWidth="4" strokeLinecap="round" />)}
            {add && b !== 0 && <path d={`M${X(end)} 230l-9 -17h18z`} fill={b > 0 ? "#2563eb" : "#b45309"} />}
            {abs && s.distance > 0 && [[lo, s.center], [s.center, hi]].map(([p, q]) => (
              <g key={p}>
                <path d={`M${X(p) + 3} 288v6H${X(q) - 3}v-6`} fill="none" stroke="#b45309" strokeWidth="4" strokeLinecap="round" />
                <text x={(X(p) + X(q)) / 2} y="312" textAnchor="middle" fontSize="17" fontWeight="700" fill="#92400e" className="font-display">{s.distance}</text>
              </g>
            ))}
            {add && <circle cx={X(s.start)} cy="236" r="9" fill="#fff" stroke="#101c38" strokeWidth="5" />}
            {ineq && <circle cx={X(s.edge)} cy="236" r="11" fill={s.op === "<=" || s.op === ">=" ? "#2563eb" : "#fff"} stroke="#1d4ed8" strokeWidth="5" />}
            {abs && [...new Set([lo, hi])].map((n) => <circle key={n} cx={X(n)} cy="236" r="10" fill="#2563eb" stroke="#1d4ed8" strokeWidth="5" />)}
          </svg>
          <span aria-hidden="true" className="pointer-events-none absolute" style={{ left: `${(Math.max(0, Math.min(VW - S, X(me) - S / 2)) / VW) * 100}%`, top: `${((226 - S * 0.86) / 340) * 100}%`, width: `${(S / VW) * 100}%`, aspectRatio: "1" }}>
            <Ace skin="student" mood={allMet ? "proud" : ineq && !r.test_in ? "confused" : "happy"} track={false} interactive={false} className="size-full" />
          </span>
        </div>
        <div aria-live="polite" className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
          <span className="font-display text-[clamp(28px,3vw,34px)] font-extrabold tabular-nums">{eq}</span>
          <span className="text-[15px] text-slate-600">{note}</span>
        </div>
      </>}
      side={<>
        {ineq && (
          <Segmented label="Symbol" dark={false} value={s.op} onChange={(op) => set({ op })}
            options={OPS.map((o) => ({ value: o, label: OP_SHOW[o], aria: OP_WORDS[o][0].toUpperCase() + OP_WORDS[o].slice(1) }))} />
        )}
        <div className="flex flex-col gap-3">{sliders}</div>
      </>}
    />
  );
}
