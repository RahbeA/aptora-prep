import { ArrowDownToLine, SearchCheck } from "lucide-react";
import { useState } from "react";
import { fmt } from "./num";
import { goalsOf, modesOf, num, Segmented, SimFrame, SimSlider, str, useNarrow } from "./frame";
import { apply, cracked, feed, FUNCTION_MODES, fnTest, machine, rule, SECRET, verdict, type FnState, type FunctionMode, type Rule } from "./function.math";
import type { EngineProps } from "./types";

const fresh = (mode: FunctionMode): FnState => ({ mode, x: mode === "crack" ? 1 : 4, a: mode === "crack" ? 1 : 2, b: mode === "crack" ? 0 : 1, log: [], checked: false });

function startOf(c: Record<string, unknown>, modes: FunctionMode[]): FnState {
  const s = (c.start ?? {}) as Record<string, unknown>;
  const mode = modes.includes(s.mode as FunctionMode) ? (s.mode as FunctionMode) : modes[0];
  const f = fresh(mode);
  return { ...f, x: num(s.x, f.x), a: num(s.a, f.a), b: num(s.b, f.b) };
}
const secretOf = (c: Record<string, unknown>): Rule =>
  Array.isArray(c.secret) && c.secret.length === 2 && c.secret.every((n) => typeof n === "number") ? (c.secret as Rule) : SECRET;

function gear(x: number, R: number) {
  let d = "";
  for (let i = 0; i < 16; i++) {
    const t = (i / 16) * Math.PI * 2, r = i % 2 ? R : R + 8, n = ((i + 0.5) / 16) * Math.PI * 2;
    d += `${i ? "L" : "M"}${(x + r * Math.cos(t)).toFixed(1)} ${(156 + r * Math.sin(t)).toFixed(1)}L${(x + r * Math.cos(n)).toFixed(1)} ${(156 + r * Math.sin(n)).toFixed(1)}`;
  }
  return d + "Z";
}
const G2 = (n: number) => 110 + n * 9.5;

/** Run inputs through f(x) = ax + b and log a table, then crack a hidden rule. */
export default function FunctionSim({ config, title, prompt }: EngineProps) {
  const goals = goalsOf(config.goals);
  const modes = modesOf(FUNCTION_MODES, config.modes);
  const secret = secretOf(config);
  const [s, setS] = useState(() => startOf(config, modes));
  const set = (p: Partial<FnState>) => setS((o) => ({ ...o, ...p }));
  const [box, ph] = useNarrow<HTMLDivElement>();
  const C = s.mode === "crack";
  const R: Rule = machine(s, secret);
  const solved = cracked(s, secret);
  const hide = C && !solved;
  const show = !C || s.log.includes(s.x);
  const VW = ph ? 420 : 720, cx = VW / 2, mw = ph ? 220 : 340, mx = cx - mw / 2;
  const gx = [cx - (ph ? 56 : 86), cx + (ph ? 56 : 86)], GR = ph ? 34 : 42, br = ph ? 34 : 38;
  const stage = (p: Partial<FnState>) => set({ ...p, checked: false, ...(C ? {} : { log: [] }) });
  const guess: Rule = C ? [s.a, s.b] : R;
  const pts = s.log.map((x) => ({ x: G2(x), y: 220 - G2(apply(R, x)) })).filter((p) => p.y > 0 && p.y < 220);
  const line = (!C && s.log.length > 1) || (C && (solved || s.checked));
  const balls = [
    { x: ph ? 50 : 96, f: "#fff", st: "#2563eb", c: "#101c38", t: fmt(s.x), l: "in" },
    { x: VW - (ph ? 50 : 96), f: show ? "#2563eb" : "#e2e8f0", st: show ? "#1b46a8" : "#94a3b8", c: show ? "#fff" : "#475569", t: show ? fmt(apply(R, s.x)) : "?", l: "out" },
  ];

  return (
    <SimFrame title={title} prompt={prompt} goals={goals} test={(w) => fnTest(w, s, secret)} onReset={() => setS(startOf(config, modes))}
      win={str(config.win, C ? `Out goes up ${secret[0]} each time in goes up 1, so it multiplies by ${secret[0]}. Then it ${secret[1] < 0 ? `takes away ${-secret[1]}` : `adds ${secret[1]}`}.` : "f(0) is always the number you add, because 0 times anything is 0.")}
      visual={<>
        <Segmented label="Mode" value={s.mode} onChange={(m) => setS(fresh(m))} options={modes.map((m) => ({ value: m, label: m === "run" ? "Run it" : "Crack the rule" }))} />
        <div ref={box} className="overflow-hidden rounded-2xl border-[1.5px] border-slate-300 bg-white">
          <svg viewBox={`0 0 ${VW} 310`} role="img" aria-label={`Function machine. ${fmt(s.x)} goes in${show ? `, ${fmt(apply(R, s.x))} comes out` : ""}.`} className="block h-auto w-full">
            <rect x="0" y="262" width={VW} height="48" fill="#cfe0f3" />
            <rect x="0" y="222" width={VW} height="20" rx="10" fill="#475569" />
            <path d={Array.from({ length: Math.floor(VW / 34) }, (_, i) => `M${i * 34 + 10} 232a8 8 0 1 0 16 0a8 8 0 1 0 -16 0`).join("")} fill="#94a3b8" stroke="#334155" strokeWidth="3" />
            <path d={`M${cx - 26} 50V56M${cx + 26} 50V56`} stroke="#101c38" strokeWidth="12" fill="none" strokeLinecap="round" />
            <rect x={mx} y="56" width={mw} height="172" rx="26" fill="#101c38" />
            <rect x={mx} y="56" width={mw} height="46" rx="23" fill="#2563eb" />
            <rect x={mx} y="80" width={mw} height="22" fill="#2563eb" />
            <text x={cx} y="88" textAnchor="middle" fontSize={ph ? 24 : 28} fontWeight="800" fill="#fff" className="font-display">{hide ? "f(x) = ?" : rule(R)}</text>
            {gx.map((x, i) => (
              <g key={i}>
                <path d={gear(x, GR)} fill={i ? "#fbbf24" : "#3478f6"} />
                <circle cx={x} cy="156" r={GR - 9} fill="#fff" />
                <text x={x} y={156 + (ph ? 8 : 9)} textAnchor="middle" fontSize={ph ? 21 : 26} fontWeight="800" fill="#101c38" className="font-display">
                  {hide ? "?" : i ? (R[1] < 0 ? `−${-R[1]}` : `+${R[1]}`) : `×${fmt(R[0])}`}
                </text>
              </g>
            ))}
            <path d={`M${gx[0] + GR + 10} 156H${gx[1] - GR - 12}${ph ? "" : "m-8 -8l8 8l-8 8"}`} stroke="#93c5fd" strokeWidth="4" fill="none" strokeLinecap="round" strokeLinejoin="round" />
            <text x={cx} y="216" textAnchor="middle" fontSize={ph ? 16 : 18} fontWeight="700" fill="#bfdbfe" className="font-display">
              {hide ? "two secret steps" : `${fmt(s.x)} → ${fmt(R[0] * s.x)} → ${fmt(apply(R, s.x))}`}
            </text>
            {balls.map((b) => (
              <g key={b.l}>
                <circle cx={b.x} cy={222 - br} r={br} fill={b.f} stroke={b.st} strokeWidth="5" />
                <text x={b.x} y={222 - br + 10} textAnchor="middle" fontSize={ph ? 27 : 30} fontWeight="800" fill={b.c} className="font-display">{b.t}</text>
                <text x={b.x} y={222 - br * 2 - 14} textAnchor="middle" fontSize="16" fontWeight="700" fill="#334155">{b.l}</text>
              </g>
            ))}
            <circle cx={cx} cy="46" r="9" fill={show ? "#4ade80" : "#fbbf24"} stroke="#101c38" strokeWidth="4" />
          </svg>
        </div>
        <div className="flex gap-3">
          <div className="flex min-w-0 flex-1 flex-col rounded-2xl border border-line bg-white p-3">
            <div className="grid grid-cols-2 border-b border-line pb-1.5 text-[13px] font-bold text-slate-500"><span>In, x</span><span>Out, f(x)</span></div>
            {s.log.slice(-5).map((x) => (
              <div key={x} className="grid grid-cols-2 border-b border-line py-1 font-display text-lg font-bold tabular-nums last:border-0"><span>{fmt(x)}</span><span>{fmt(apply(R, x))}</span></div>
            ))}
            {!s.log.length && <p className="py-2 text-sm text-slate-500">Feed in a number to start the table.</p>}
          </div>
          <div className="shrink-0 overflow-hidden rounded-2xl border border-line bg-white" style={{ width: ph ? 148 : 220 }}>
            <svg viewBox="0 0 220 220" role="img" aria-label="Graph of the pairs in the table" className="block h-auto w-full">
              <path d={[15, 34, 53, 72, 91, 129, 148, 167, 186, 205].map((v) => `M${v} 0V220M0 ${v}H220`).join("")} stroke="#e8edf4" strokeWidth="1" />
              <path d="M0 110H220M110 0V220" stroke="#101c38" strokeWidth="2" />
              {line && <path d={`M${G2(-12)} ${220 - G2(apply(guess, -12))}L${G2(12)} ${220 - G2(apply(guess, 12))}`} stroke="#93b8fb" strokeWidth="4" strokeDasharray="7 6" />}
              {pts.map((p, i) => <circle key={i} cx={p.x} cy={p.y} r="7" fill="#2563eb" stroke="#fff" strokeWidth="2.5" />)}
            </svg>
          </div>
        </div>
      </>}
      side={<>
        <div className="flex flex-col gap-3">
          <SimSlider label="Number going in" value={s.x} min={-5} max={6} onChange={(x) => set({ x })} />
          <button type="button" onClick={() => set({ log: feed(s.log, s.x) })} disabled={s.log.includes(s.x)} className="btn btn-primary min-h-[46px] justify-center text-[15px]">
            <ArrowDownToLine className="size-[17px]" aria-hidden="true" />{s.log.includes(s.x) ? "Already in the table" : "Feed it in"}
          </button>
        </div>
        <div className="flex flex-col gap-3">
          <p className="text-xs font-bold tracking-[0.06em] text-slate-500">{C ? "YOUR GUESS" : "SET THE STAGES"}</p>
          <SimSlider label="Multiply by" value={s.a} min={-3} max={4} onChange={(a) => stage({ a })} show={(v) => `× ${fmt(v)}`} />
          <SimSlider label="Then add" value={s.b} min={-6} max={6} onChange={(b) => stage({ b })} show={(v) => (v > 0 ? "+" : "") + fmt(v)} />
          {C && (
            <button type="button" onClick={() => set({ checked: true })} className="btn btn-secondary min-h-[46px] justify-center text-[15px]">
              <SearchCheck className="size-[17px]" aria-hidden="true" />Check my rule
            </button>
          )}
          <div aria-live="polite">
            {C && s.checked && <p className={`rounded-xl px-3.5 py-2.5 text-[15px] ${solved ? "bg-green-50 text-green-800" : "bg-[#fff7ea] text-amber-900"}`}>{verdict(s, secret)}</p>}
          </div>
        </div>
      </>}
    />
  );
}
