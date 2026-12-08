import { ArrowDown, ArrowLeft, ArrowRight, ArrowUp } from "lucide-react";
import { useRef, useState } from "react";
import { arrowNudge, goalsOf, SimFrame, str, useSvgDrag } from "./frame";
import { angles, GEO_START, geoTest, moveCorner, type Pt, type Tri } from "./geometry.math";
import type { EngineProps } from "./types";

const COL = ["#1d4ed8", "#92400e", "#101c38"];
const FILL = ["#dbeafe", "#fde9c8", "#dfe5ee"];
const NAMES = "ABC";
const GRID = [...Array.from({ length: 14 }, (_, i) => `M${(i + 1) * 40} 0V440`), ...Array.from({ length: 10 }, (_, i) => `M0 ${(i + 1) * 40}H600`)].join("");

function startOf(c: Record<string, unknown>): Tri {
  const p = ((c.start ?? {}) as Record<string, unknown>).points;
  return Array.isArray(p) && p.length === 3 ? (p as Tri) : GEO_START;
}

/** Drag triangle corners; the rounded angles always add to 180. */
export default function GeometrySim({ config, title, prompt }: EngineProps) {
  const goals = goalsOf(config.goals);
  const [P, setP] = useState<Tri>(() => startOf(config));
  const [act, setAct] = useState(2);
  const d = angles(P);
  const put = (i: number, q: Pt) => { const n = moveCorner(P, i, q); if (n) { setP(n); setAct(i); } };
  const nudge = (dx: number, dy: number) => put(act, [P[act][0] + dx, P[act][1] + dy]);
  const grab = useRef<number | null>(null);
  const snapPt = (q: [number, number]): Pt => [Math.round(q[0] / 10) * 10, Math.round(q[1] / 10) * 10];
  const drag = useSvgDrag(600, 440, (q) => {
    let best = 0, m = 1e9;
    P.forEach((p, i) => { const k = Math.hypot(p[0] - q[0], p[1] - q[1]); if (k < m) { m = k; best = i; } });
    if (m >= 70) return false;
    grab.current = best;
    setAct(best);
    return true;
  }, (q) => { if (grab.current !== null) put(grab.current, snapPt(q)); });

  return (
    <SimFrame title={title} prompt={prompt} goals={goals} test={(w) => geoTest(w, P)} onReset={() => { setP(startOf(config)); setAct(2); }}
      win={str(config.win, "Corners move, angles change, and the total stays 180°. If you know two angles, you know the third.")}
      visual={<>
        <div tabIndex={0} role="application" onKeyDown={(e) => arrowNudge(e, nudge, 10)}
          aria-label={`Triangle. Angles ${d.map((x, i) => `${NAMES[i]} ${x}`).join(", ")} degrees. Arrow keys move corner ${NAMES[act]}.`}
          className="overflow-hidden rounded-2xl border-[1.5px] border-slate-300 bg-white">
          <svg {...drag} viewBox="0 0 600 440" aria-hidden="true" className="block h-auto w-full cursor-grab touch-none select-none">
            <path d={GRID} stroke="#eef2f7" strokeWidth="1" fill="none" />
            <path d={`M${P.map((p) => p.join(" ")).join("L")}Z`} fill="#eef4ff" stroke="#101c38" strokeWidth="3.5" strokeLinejoin="round" />
            {P.map((_, i) => <Corner key={`a${i}`} P={P} i={i} deg={d[i]} part="arc" />)}
            {P.map((_, i) => <Corner key={`l${i}`} P={P} i={i} deg={d[i]} part="label" on={act === i} />)}
          </svg>
        </div>
        <div className="flex flex-col gap-2">
          <div aria-hidden="true" className="flex h-[34px] gap-[3px]">
            {d.map((x, i) => (
              <span key={i} className="grid place-items-center overflow-hidden rounded-lg text-sm font-bold text-white" style={{ width: `${((x / 180) * 100).toFixed(1)}%`, background: COL[i] }}>{NAMES[i]}</span>
            ))}
          </div>
          <p aria-live="polite" className="font-display text-xl font-extrabold tabular-nums">{d.join("° + ")}° = 180°</p>
        </div>
      </>}
      side={
        <div className="flex flex-col gap-2.5">
          <p className="text-xs font-bold tracking-[0.06em] text-slate-500">MOVE A CORNER</p>
          <div className="grid grid-cols-3 gap-2">
            {d.map((x, i) => (
              <button key={i} type="button" onClick={() => setAct(i)} aria-pressed={act === i}
                className={`flex min-h-14 cursor-pointer flex-col items-center justify-center rounded-xl border-2 text-navy ${act === i ? "border-blue-600 bg-[#f0f6ff]" : "border-slate-300 bg-white"}`}>
                <span className="font-display text-[17px] font-extrabold leading-tight">{NAMES[i]}</span>
                <span className="text-[13px] text-slate-600">{act === i ? "Moving" : `${x}°`}</span>
              </button>
            ))}
          </div>
          <div className="flex gap-2">
            {([[ArrowLeft, "Move left", -10, 0], [ArrowRight, "Move right", 10, 0], [ArrowUp, "Move up", 0, -10], [ArrowDown, "Move down", 0, 10]] as const).map(([I, l, dx, dy]) => (
              <button key={l} type="button" onClick={() => nudge(dx, dy)} aria-label={`${l}, corner ${NAMES[act]}`}
                className="grid h-11 flex-1 cursor-pointer place-items-center rounded-xl border border-slate-300 bg-white text-navy"><I className="size-[19px]" aria-hidden="true" /></button>
            ))}
          </div>
        </div>
      }
    />
  );
}

function Corner({ P, i, deg, part, on = false }: { P: Tri; i: number; deg: number; part: "arc" | "label"; on?: boolean }) {
  const p = P[i], A = P[(i + 1) % 3], B = P[(i + 2) % 3];
  const unit = (q: Pt): Pt => { const L = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return [(q[0] - p[0]) / L, (q[1] - p[1]) / L]; };
  const u = unit(A), v = unit(B);
  if (part === "arc") {
    const r = 44, q = 26;
    const sweep = u[0] * v[1] - u[1] * v[0] > 0 ? 1 : 0;
    const d = deg === 90
      ? `M${p[0] + u[0] * q} ${p[1] + u[1] * q}L${p[0] + (u[0] + v[0]) * q} ${p[1] + (u[1] + v[1]) * q}L${p[0] + v[0] * q} ${p[1] + v[1] * q}L${p[0]} ${p[1]}Z`
      : `M${p[0]} ${p[1]}L${p[0] + u[0] * r} ${p[1] + u[1] * r}A${r} ${r} 0 0 ${sweep} ${p[0] + v[0] * r} ${p[1] + v[1] * r}Z`;
    return <path d={d} fill={FILL[i]} stroke={COL[i]} strokeWidth="2.5" />;
  }
  const bi = [u[0] + v[0], u[1] + v[1]], bl = Math.hypot(bi[0], bi[1]) || 1;
  const tx = p[0] + (bi[0] / bl) * 78, ty = p[1] + (bi[1] / bl) * 78;
  return (
    <g>
      <rect x={tx - 26} y={ty - 14} width="52" height="28" rx="8" fill={COL[i]} />
      <text x={tx} y={ty + 5.5} textAnchor="middle" fontSize="15" fontWeight="700" fill="#fff">{deg}°</text>
      <circle cx={p[0]} cy={p[1]} r={on ? 19 : 16} fill="#fff" stroke={COL[i]} strokeWidth={on ? 5 : 3} />
      <text x={p[0]} y={p[1] + 5} textAnchor="middle" fontSize="14" fontWeight="800" fill={COL[i]} className="font-display">{NAMES[i]}</text>
    </g>
  );
}
