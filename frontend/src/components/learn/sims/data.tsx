import { Minus, Plus } from "lucide-react";
import { useRef, useState } from "react";
import { fmt } from "./num";
import { goalsOf, modesOf, Readout, Segmented, SimFrame, str, useNarrow, useSvgDrag } from "./frame";
import { DATA_MODES, dataTest, mean, median, setValue, type DataMode } from "./data.math";
import type { EngineProps } from "./types";

const VALUES = [70, 78, 80, 86, 91];
const MINUTES = [10, 20, 25, 35, 45];
const LABEL: Record<DataMode, string> = { bar: "Bar chart", scatter: "Scatterplot" };
const Y = (v: number) => 316 - v * 2.9;

const ints = (v: unknown, n?: number) => (Array.isArray(v) && v.length >= 3 && (!n || v.length === n) && v.every((x) => typeof x === "number") ? (v as number[]) : null);

/** Edit a table or drag bars; the mean and median move. */
export default function DataSim({ config, title, prompt }: EngineProps) {
  const goals = goalsOf(config.goals);
  const modes = modesOf(DATA_MODES, config.modes);
  const start = ints(config.values) ?? VALUES;
  const xs = ints(config.x, start.length) ?? (start.length === 5 ? MINUTES : start.map((_, i) => (i + 1) * 10));
  const item = str(config.label, "Quiz"), xl = str(config.x_label, "Minutes"), yl = str(config.y_label, "Score");
  const startMode = (((config.start ?? {}) as Record<string, unknown>).mode as DataMode) ?? modes[0];
  const [v, setV] = useState(start);
  const [mode, setMode] = useState<DataMode>(modes.includes(startMode) ? startMode : modes[0]);
  const sc = mode === "scatter";
  const n = v.length;
  const xMax = Math.max(...xs, 1);
  const X = (i: number) => (sc ? 70 + (xs[i] / xMax) * 480 : 44 + (546 / n) * (i + 0.5));
  const bw = Math.min(60, (546 / n) * 0.65);
  const a = mean(v), d = median(v), up = a >= d;
  const [box, ph] = useNarrow<HTMLDivElement>();
  const af = ph ? 21 : 14, vf = ph ? 22 : 16, rh = ph ? 34 : 24;
  const grab = useRef<number | null>(null);
  const drag = useSvgDrag(600, 360, ([px, py]) => {
    let b = 0, m = 1e9;
    v.forEach((_, i) => { const k = Math.abs(X(i) - px); if (k < m) { m = k; b = i; } });
    if (m >= 46) return false;
    grab.current = b;
    setV((o) => setValue(o, b, (316 - py) / 2.9));
    return true;
  }, ([, py]) => { if (grab.current !== null) { const b = grab.current; setV((o) => setValue(o, b, (316 - py) / 2.9)); } });
  const ref = (l: string, val: number, c: string, dash: string, above: boolean) => {
    const t = `${l} ${fmt(val, 1)}`, w = t.length * (ph ? 11.5 : 8) + 14, y = Y(val), ry = above ? y - rh - 3 : y + 3;
    return (
      <g key={l}>
        <line x1="44" x2="590" y1={y} y2={y} stroke={c} strokeWidth="3" strokeDasharray={dash || undefined} />
        <rect x={590 - w} y={ry} width={w} height={rh} rx="7" fill={c} />
        <text x={590 - w / 2} y={ry + rh * 0.7} textAnchor="middle" fontSize={af} fontWeight="700" fill="#fff">{t}</text>
      </g>
    );
  };
  const btn = "grid size-11 shrink-0 cursor-pointer place-items-center rounded-xl border border-slate-300 bg-white text-navy";

  return (
    <SimFrame title={title} prompt={prompt} goals={goals} test={(w) => dataTest(w, v, mode)} onReset={() => setV(start)}
      win={str(config.win, Math.abs(a - d) < 1e-9 ? `Both are ${fmt(d, 1)}. The values balance evenly around the middle one.` : "One far-off value pulls the mean. The median only cares about the middle value.")}
      visual={<>
        <Segmented label="Chart type" value={mode} onChange={setMode} options={modes.map((m) => ({ value: m, label: LABEL[m] }))} />
        <div ref={box} className="overflow-hidden rounded-2xl border-[1.5px] border-slate-300 bg-white">
          <svg {...drag} viewBox="0 0 600 360" role="img" aria-label={`${yl}s ${v.join(", ")}. Mean ${fmt(a, 1)}, median ${fmt(d, 1)}.`} className="block h-auto w-full cursor-ns-resize touch-none select-none">
            {[0, 25, 50, 75, 100].map((g) => (
              <g key={g}><line x1="44" x2="590" y1={Y(g)} y2={Y(g)} stroke="#eef2f7" strokeWidth="1.5" /><text x="36" y={Y(g) + 5} textAnchor="end" fontSize={af} fill="#475569">{g}</text></g>
            ))}
            {v.map((val, i) => {
              const x = X(i), y = Y(val);
              return (
                <g key={i}>
                  {sc ? <circle cx={x} cy={y} r="10" fill="#2563eb" />
                    : val < 3 ? <path d={`M${x - bw / 2} 313h${bw}v3h${-bw}z`} fill="#93b8fb" />
                      : <path d={`M${x - bw / 2} 316V${y + 8}q0 -8 8 -8h${bw - 16}q8 0 8 8V316z`} fill="#93b8fb" />}
                  <text x={x} y="346" textAnchor="middle" fontSize={af} fill="#475569">{sc ? `${xs[i]}${i ? "" : ` ${xl.toLowerCase()}`}` : `${item} ${i + 1}`}</text>
                </g>
              );
            })}
            {ref("Mean", a, "#101c38", "", up)}
            {ref("Median", d, "#92400e", "10 7", !up)}
            {v.map((val, i) => (
              <text key={i} x={X(i)} y={sc ? Y(val) + (ph ? 38 : 32) : val > 14 ? 304 : Y(val) - 10} textAnchor="middle" fontSize={vf} fontWeight="700" fill="#101c38"
                stroke={sc || val <= 14 ? "#fff" : "#93b8fb"} strokeWidth="5" paintOrder="stroke" strokeLinejoin="round">{val}</text>
            ))}
          </svg>
        </div>
        <div className="grid grid-cols-2 gap-2">
          <Readout label="Mean" value={fmt(a, 1)} note={`${v.reduce((p, q) => p + q, 0)} ÷ ${n}`} />
          <Readout label="Median" value={fmt(d, 1)} note={n % 2 ? `the middle ${yl.toLowerCase()}` : "halfway between the middle two"} color="#92400e" />
        </div>
      </>}
      side={
        <div role="table" aria-label={`${yl}s you can change`} className="flex flex-col gap-1.5">
          <div role="row" className="grid grid-cols-[1fr_auto_auto] gap-2 px-1 text-xs font-bold tracking-[0.04em] text-slate-500">
            <span role="columnheader">{item}</span><span role="columnheader" className="w-16 text-right">{xl}</span><span role="columnheader" className="w-[150px] text-center">{yl}</span>
          </div>
          {v.map((val, i) => (
            <div role="row" key={i} className="grid grid-cols-[1fr_auto_auto] items-center gap-2 rounded-xl border border-line px-2 py-1">
              <span role="rowheader" className="text-[15px] font-semibold">{item} {i + 1}</span>
              <span role="cell" className="w-16 text-right tabular-nums text-slate-600">{xs[i]}</span>
              <span role="cell" className="flex w-[150px] items-center gap-1">
                <button type="button" className={btn} onClick={() => setV(setValue(v, i, val - 5))} aria-label={`Lower ${item.toLowerCase()} ${i + 1} by 5`}><Minus className="size-4" aria-hidden="true" /></button>
                <input type="text" inputMode="numeric" value={val} aria-label={`${item} ${i + 1} ${yl.toLowerCase()}`}
                  onChange={(e) => setV(setValue(v, i, e.target.value === "" ? 0 : Number(e.target.value)))}
                  className="h-11 w-full min-w-0 rounded-lg border border-slate-300 text-center font-display text-lg font-bold tabular-nums" />
                <button type="button" className={btn} onClick={() => setV(setValue(v, i, val + 5))} aria-label={`Raise ${item.toLowerCase()} ${i + 1} by 5`}><Plus className="size-4" aria-hidden="true" /></button>
              </span>
            </div>
          ))}
        </div>
      }
    />
  );
}
