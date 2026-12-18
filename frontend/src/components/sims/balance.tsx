import { Divide, Minus, Plus, Scale, TriangleAlert } from "lucide-react";
import { useState, type ReactElement } from "react";
import { goalsOf, Segmented, SimFrame, str, useNarrow } from "./frame";
import { apply, balanceTest, canApply, divide, divisor, equation, pansOf, PROBLEMS, side, solution, tilt, type Pans, type Problem, type Step } from "./balance.math";
import type { EngineProps } from "./types";

function problemsOf(c: Record<string, unknown>): Problem[] {
  const v = c.problems;
  const ok = (p: unknown): p is Problem => !!p && typeof p === "object" && Array.isArray((p as Problem).left) && Array.isArray((p as Problem).right);
  const list = Array.isArray(v) ? v.filter(ok) : [];
  return list.length ? list : PROBLEMS;
}

/** Boxes and weights on a scale that really tips. Negatives are balloons. Each level step is logged. */
export default function BalanceSim({ config, title, prompt, onComplete }: EngineProps) {
  const goals = goalsOf(config.goals);
  const probs = problemsOf(config);
  const first = Math.min(probs.length - 1, Math.max(0, Number(((config.start ?? {}) as Record<string, unknown>).problem) || 0));
  const [p, setP] = useState(first);
  const [v, setV] = useState<Pans>(() => pansOf(probs[first]));
  const [which, setWhich] = useState(0);
  const [log, setLog] = useState<Step[]>([]);
  const [box, ph] = useNarrow<HTMLDivElement>();
  const X = solution(probs[p]);
  const diff = tilt(v, X), level = diff === 0;
  const pick = (i: number) => { setP(i); setV(pansOf(probs[i])); setWhich(0); setLog([]); };
  const act = (dx: number, dn: number) => { const r = apply(v, log, which, dx, dn, X); setV(r.v); setLog(r.log); };
  const g = divisor(v);

  const VW = ph ? 440 : 760, cx = VW / 2, bl = ph ? 112 : 206, pw = ph ? 176 : 250;
  const ang = (Math.max(-11, Math.min(11, diff * 3)) * Math.PI) / 180;
  const E: [number, number][] = [[cx - bl * Math.cos(ang), 84 + bl * Math.sin(ang)], [cx + bl * Math.cos(ang), 84 - bl * Math.sin(ang)]];
  const bs = ph ? 40 : 50, us = ph ? 26 : 32;
  const items: ReactElement[] = [], strings: ReactElement[] = [];
  E.forEach(([x, y], k) => {
    const a = v[k * 2], n = v[k * 2 + 1], ty = y + 214, W = pw - 24;
    const place = (i: number, total: number, per: number, sz: number, base: number) => [x - (Math.min(per, total - Math.floor(i / per) * per) * (sz + 3)) / 2 + (i % per) * (sz + 3), base - (Math.floor(i / per) + 1) * (sz + 3)];
    const pb = Math.floor(W / (bs + 3)), pu = Math.floor(W / (us + 3));
    for (let i = 0; i < a; i++) {
      const [ix, iy] = place(i, a, pb, bs, ty);
      items.push(<g key={`x${k}${i}`}><rect x={ix} y={iy} width={bs} height={bs} rx="10" fill="#2563eb" stroke="#1b46a8" strokeWidth="3" /><text x={ix + bs / 2} y={iy + bs * 0.68} textAnchor="middle" fontSize={bs * 0.56} fontWeight="800" fill="#fff" className="font-display">x</text></g>);
    }
    const base = ty - Math.ceil(a / pb) * (bs + 3);
    for (let i = 0; i < n; i++) {
      const [ix, iy] = place(i, n, pu, us, base);
      items.push(<g key={`o${k}${i}`}><rect x={ix} y={iy} width={us} height={us} rx="8" fill="#fbbf24" stroke="#b45309" strokeWidth="3" /><text x={ix + us / 2} y={iy + us * 0.7} textAnchor="middle" fontSize={us * 0.6} fontWeight="800" fill="#6b2f05" className="font-display">1</text></g>);
    }
    for (let i = 0; i < -n; i++) {
      const bw = us * 1.25, ix = x - (-n * (bw + 6)) / 2 + i * (bw + 6), iy = y + 44 + (i % 2) * 12;
      strings.push(<path key={`s${k}${i}`} d={`M${ix + bw / 2} ${iy + bw * 1.15}L${x} ${base}`} stroke="#64748b" strokeWidth="2" fill="none" />);
      items.push(<g key={`b${k}${i}`}><rect x={ix} y={iy} width={bw} height={bw * 1.15} rx={bw / 2} fill="#fecdd3" stroke="#be123c" strokeWidth="3" /><text x={ix + bw / 2} y={iy + bw * 0.74} textAnchor="middle" fontSize={bw * 0.46} fontWeight="800" fill="#881337" className="font-display">−1</text></g>);
    }
  });
  const ops: [string, typeof Minus, boolean, () => void][] = [
    ["Take away x", Minus, canApply(v, which, -1, 0), () => act(-1, 0)],
    ["Take away 1", Minus, canApply(v, which, 0, -1), () => act(0, -1)],
    ["Add x", Plus, canApply(v, which, 1, 0), () => act(1, 0)],
    ["Add 1", Plus, canApply(v, which, 0, 1), () => act(0, 1)],
  ];
  const tipped = `Tipped ${diff > 0 ? "left" : "right"}`;

  return (
    <SimFrame title={title} prompt={prompt} goals={goals} onComplete={onComplete} test={(w) => balanceTest(w, v, X, p)} onReset={() => pick(first)}
      win={str(config.win, `x = ${X}. You did the same thing to both sides every time, so it stayed true.`)}
      visual={<>
        {probs.length > 1 && (
          <Segmented label="Equation" dark={false} value={p} onChange={pick} options={probs.map((q, i) => ({ value: i, label: equation(pansOf(q)) }))} />
        )}
        <div ref={box} className="overflow-hidden rounded-2xl border-[1.5px] border-slate-300 bg-white">
          <svg viewBox={`0 0 ${VW} 400`} role="img" aria-label={`Left pan: ${side(v[0], v[1])}. Right pan: ${side(v[2], v[3])}. ${level ? "Balanced" : tipped}.`} className="block h-auto w-full">
            <rect x="0" y="352" width={VW} height="48" fill="#dbe6f4" />
            <path d={`M${cx - 7} 84H${cx + 7}V342H${cx + 62}Q${cx + 70} 342 ${cx + 70} 360H${cx - 70}Q${cx - 70} 342 ${cx - 62} 342H${cx - 7}Z`} fill="#101c38" />
            <circle cx={cx} cy="84" r="13" fill="#3478f6" stroke="#101c38" strokeWidth="5" />
            <line x1={E[0][0]} y1={E[0][1]} x2={E[1][0]} y2={E[1][1]} stroke="#101c38" strokeWidth="11" strokeLinecap="round" />
            <circle cx={cx} cy="84" r="7" fill="#fff" />
            {E.map(([x, y], k) => (
              <g key={k}>
                <path d={`M${x - pw / 2 + 8} ${y + 214}L${x} ${y}L${x + pw / 2 - 8} ${y + 214}`} stroke="#64748b" strokeWidth="3" fill="none" />
                <path d={`M${x - pw / 2} ${y + 212}h${pw}q-8 24 -34 24h${-(pw - 68)}q-26 0 -34 -24z`} fill="#475569" />
              </g>
            ))}
            {strings}
            {items}
          </svg>
        </div>
        <div aria-live="polite" className="flex flex-wrap items-center gap-x-4 gap-y-1">
          <span className="font-display text-[clamp(26px,3vw,34px)] font-extrabold">{side(v[0], v[1])} {level ? "=" : "≠"} {side(v[2], v[3])}</span>
          <span className={`inline-flex items-center gap-1.5 text-[15px] font-semibold ${level ? "text-green-700" : "text-red-700"}`}>
            {level ? <Scale className="size-[18px]" aria-hidden="true" /> : <TriangleAlert className="size-[18px]" aria-hidden="true" />}
            {level ? "Balanced" : `${tipped}. Do the same to the other side.`}
          </span>
        </div>
      </>}
      side={<>
        <div className="flex flex-col gap-2.5">
          <p className="text-xs font-bold tracking-[0.06em] text-slate-500">DO THIS TO</p>
          <Segmented label="Which side" value={which} onChange={setWhich} options={["Both sides", "Left only", "Right only"].map((l, i) => ({ value: i, label: l }))} />
          <div className="grid grid-cols-2 gap-2">
            {ops.map(([l, I, ok, go]) => (
              <button key={l} type="button" onClick={go} disabled={!ok} className="btn btn-secondary min-h-11 justify-center px-3 text-sm disabled:opacity-40">
                <I className="size-4" aria-hidden="true" />{l}
              </button>
            ))}
            <button type="button" onClick={() => { const r = divide(v, log); setV(r.v); setLog(r.log); }} disabled={!(level && g > 1)}
              className="btn btn-secondary col-span-2 min-h-11 justify-center px-3 text-sm disabled:opacity-40">
              <Divide className="size-4" aria-hidden="true" />{g > 1 ? `Divide both by ${g}` : "Divide both sides"}
            </button>
          </div>
        </div>
        {log.length > 0 && (
          <div className="flex flex-col gap-1.5">
            <p className="text-xs font-bold tracking-[0.06em] text-slate-500">YOUR STEPS</p>
            <ol className="flex flex-col gap-1">
              {log.map(([e, t], i) => (
                <li key={i} className="flex items-baseline justify-between gap-3 rounded-lg bg-canvas px-3 py-1.5">
                  <span className="font-display text-[17px] font-bold">{e}</span><span className="text-[13px] text-slate-600">{t}</span>
                </li>
              ))}
            </ol>
          </div>
        )}
      </>}
    />
  );
}
