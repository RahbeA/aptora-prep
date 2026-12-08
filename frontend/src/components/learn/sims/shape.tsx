import { Maximize2 } from "lucide-react";
import { useRef, useState } from "react";
import { fmt } from "./num";
import { goalsOf, modesOf, num, Readout, Segmented, SimFrame, SimSlider, str, useNarrow, useSvgDrag } from "./frame";
import { canDouble, compare, double, MAX, measures, SHAPE_MODES, SHAPE_START, shapeTest, slants, type ShapeMode, type ShapeState } from "./shape.math";
import type { EngineProps } from "./types";

const LABEL: Record<ShapeMode, string> = { rectangle: "Rectangle", triangle: "Triangle", circle: "Circle", box: "Box" };

function startOf(c: Record<string, unknown>, modes: ShapeMode[]): ShapeState {
  const s = (c.start ?? {}) as Record<string, unknown>;
  const D = SHAPE_START;
  return {
    mode: modes.includes(s.mode as ShapeMode) ? (s.mode as ShapeMode) : modes[0],
    w: num(s.w, D.w), h: num(s.h, D.h), r: num(s.r, D.r), l: num(s.l, D.l), d: num(s.d, D.d), t: num(s.t, D.t), old: null,
  };
}

const Lab = ({ x, y, t }: { x: number; y: number; t: string }) => {
  const w = t.length * 9.5 + 16;
  return (
    <g>
      <rect x={x - w / 2} y={y - 14} width={w} height="28" rx="8" fill="#fff" stroke="#b45309" strokeWidth="2" />
      <text x={x} y={y + 6} textAnchor="middle" fontSize="17" fontWeight="800" fill="#7c3a06" className="font-display">{t}</text>
    </g>
  );
};

/** Rectangle, triangle, circle and box with live perimeter, area and volume. Doubling shows the scale factor. */
export default function ShapeSim({ config, title, prompt }: EngineProps) {
  const goals = goalsOf(config.goals);
  const modes = modesOf(SHAPE_MODES, config.modes);
  const [s, setS] = useState(() => startOf(config, modes));
  const set = (p: Partial<ShapeState>) => setS((o) => ({ ...o, ...p, old: null }));
  const [box, ph] = useNarrow<HTMLDivElement>();
  const M = s.mode, P = M === "rectangle", Tr = M === "triangle", Ci = M === "circle", Bx = M === "box";
  const VW = ph ? 400 : 640, VH = ph ? 340 : 440, u = ph ? 26 : 34, ox = ph ? 44 : 100, oy = VH - (ph ? 42 : 54);
  const cxx = VW / 2, cyy = VH / 2, cu = ph ? 30 : 38, bu = ph ? 30 : 40;
  const { l: L, d: D, t: H } = s;
  const iso = (a: number, b: number, c: number): [number, number] => [(ph ? 168 : 300) + (a - b) * bu * 0.82, VH - (ph ? 36 : 44) + (a + b) * bu * 0.4 - c * bu * 0.94 - (L + D) * bu * 0.4];
  const pt = (q: [number, number, number][]) => q.map((z) => iso(...z).map((n) => n.toFixed(1)).join(" ")).join("L");
  const m = measures(s);
  let faces: { d: string; f: string; w: number }[] = [], cells = "", dim = "", ghost = "", hx = 0, hy = 0;
  let labs: { x: number; y: number; t: string }[] = [];
  if (P || Tr) {
    const x2 = ox + s.w * u, y2 = oy - s.h * u;
    hx = x2; hy = y2;
    if (P) {
      faces = [{ d: `M${ox} ${oy}H${x2}V${y2}H${ox}Z`, f: "#dbeafe", w: 4 }];
      for (let i = 1; i < s.w; i++) cells += `M${ox + i * u} ${oy}V${y2}`;
      for (let i = 1; i < s.h; i++) cells += `M${ox} ${oy - i * u}H${x2}`;
      if (s.old) ghost = `M${ox} ${oy}h${s.old[0] * u}v${-s.old[1] * u}h${-s.old[0] * u}Z`;
    } else {
      const ax = ox + s.w * u * 0.35;
      ghost = s.old ? `M${ox} ${oy}L${ox + s.old[0] * u} ${oy}L${ox + s.old[0] * u * 0.35} ${oy - s.old[1] * u}Z` : `M${ox} ${oy}H${x2}V${y2}H${ox}Z`;
      faces = [{ d: `M${ox} ${oy}H${x2}L${ax} ${y2}Z`, f: "#dbeafe", w: 4 }];
      dim = `M${ax} ${y2}V${oy}m0 -14h14v14`;
    }
    labs = [{ x: ox + (s.w * u) / 2, y: oy + (ph ? 20 : 26), t: String(s.w) }, Tr ? { x: ox + s.w * u * 0.35 + (ph ? 22 : 28), y: oy - (s.h * u) / 2, t: String(s.h) } : { x: ox - (ph ? 22 : 32), y: oy - (s.h * u) / 2, t: String(s.h) }];
  }
  if (Ci) {
    const R = s.r * cu;
    hx = cxx + R; hy = cyy;
    const circ = (r: number) => `M${cxx - r} ${cyy}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0`;
    faces = [{ d: circ(R), f: "#dbeafe", w: 4 }];
    dim = `M${cxx} ${cyy}H${cxx + R}`;
    labs = [{ x: cxx + R / 2, y: cyy - 22, t: `r = ${s.r}` }];
    if (s.old) ghost = circ(s.old[0] * cu);
  }
  if (Bx) {
    faces = [
      { d: `M${pt([[0, 0, H], [L, 0, H], [L, D, H], [0, D, H]])}Z`, f: "#bfdbfe", w: 3 },
      { d: `M${pt([[0, D, 0], [L, D, 0], [L, D, H], [0, D, H]])}Z`, f: "#7aa7f9", w: 3 },
      { d: `M${pt([[L, 0, 0], [L, D, 0], [L, D, H], [L, 0, H]])}Z`, f: "#4f86f0", w: 3 },
    ];
    const ln = (a: [number, number, number], b: [number, number, number]) => { cells += `M${pt([a, b])}`; };
    for (let i = 1; i < L; i++) { ln([i, 0, H], [i, D, H]); ln([i, D, 0], [i, D, H]); }
    for (let i = 1; i < D; i++) { ln([0, i, H], [L, i, H]); ln([L, i, 0], [L, i, H]); }
    for (let i = 1; i < H; i++) { ln([0, D, i], [L, D, i]); ln([L, D, i], [L, 0, i]); }
    const a = iso(L / 2, D, 0), b = iso(L, D / 2, 0), c = iso(0, D, H / 2);
    labs = [{ x: a[0] - 14, y: a[1] + 20, t: String(L) }, { x: b[0] + 16, y: b[1] + 20, t: String(D) }, { x: c[0] - 26, y: c[1], t: String(H) }];
    [hx, hy] = iso(L, D, H);
  }
  const cl = (v: number, hi: number) => Math.max(1, Math.min(hi, Math.round(v)));
  const b0 = useRef<[number, number, number, number] | null>(null);
  const to = ([x, y]: [number, number]) => {
    if (P || Tr) set({ w: cl((x - ox) / u, MAX.w), h: cl((oy - y) / u, MAX.h) });
    else if (Ci) set({ r: cl(Math.hypot(x - cxx, y - cyy) / cu, MAX.r) });
    else if (b0.current) set({ l: cl(b0.current[2] + (x - b0.current[0]) / bu / 0.9, MAX.l), t: cl(b0.current[3] - (y - b0.current[1]) / bu, MAX.t) });
  };
  const drag = useSvgDrag(VW, VH, (p) => { b0.current = [p[0], p[1], s.l, s.t]; if (!Bx) to(p); return true; }, to);
  const stats: [string, string, string, string][] = P ? [["Perimeter", fmt(m.perimeter), `2 × (${s.w} + ${s.h})`, "#92400e"], ["Area", fmt(m.area), `${s.w} × ${s.h} squares`, "#1d4ed8"]]
    : Tr ? [["Perimeter", `≈ ${fmt(s.w + slants(s)[0] + slants(s)[1], 1)}`, "add all three sides", "#92400e"], ["Area", fmt(m.area, 1), `½ × ${s.w} × ${s.h}`, "#1d4ed8"]]
      : Ci ? [["Circumference", `${2 * s.r}π`, `2 × π × ${s.r}, about ${fmt(2 * Math.PI * s.r, 1)}`, "#92400e"], ["Area", `${s.r * s.r}π`, `π × ${s.r}², about ${fmt(Math.PI * s.r * s.r, 1)}`, "#1d4ed8"]]
        : [["Surface area", fmt(m.surface), "all six faces", "#92400e"], ["Volume", fmt(m.volume), `${L} × ${D} × ${H} cubes`, "#1d4ed8"]];
  const can = canDouble(s);

  return (
    <SimFrame title={title} prompt={prompt} goals={goals} test={(w) => shapeTest(w, s)} onReset={() => setS(startOf(config, modes))}
      win={str(config.win, P ? "Same area, less fence. Closer to a square means a shorter trip around." : Tr ? "A triangle is always half the rectangle with the same base and height." : Ci ? "Area uses r squared, so a small change in radius moves it a lot." : "Doubling all three sides makes 2 × 2 × 2 = 8 times the volume.")}
      visual={<>
        <Segmented label="Shape" value={M} onChange={(mode) => setS((o) => ({ ...o, mode, old: null, ...(mode === "triangle" && o.mode !== "triangle" ? { w: 8, h: 5 } : {}) }))}
          options={modes.map((k) => ({ value: k, label: LABEL[k] }))} />
        <div ref={box} className="overflow-hidden rounded-2xl border-[1.5px] border-slate-300 bg-white">
          <svg {...drag} viewBox={`0 0 ${VW} ${VH}`} role="img" aria-label={`${LABEL[M]} with sides ${sides(s).join(" by ")}`} className="block h-auto w-full cursor-grab touch-none select-none">
            {(P || Tr) && <path d={Array.from({ length: MAX.w + 1 }, (_, i) => `M${ox + i * u} ${oy}V${oy - MAX.h * u}`).join("") + Array.from({ length: MAX.h + 1 }, (_, i) => `M${ox} ${oy - i * u}H${ox + MAX.w * u}`).join("")} stroke="#eef2f7" strokeWidth="1.5" />}
            {ghost && <path d={ghost} fill="none" stroke="#94a3b8" strokeWidth="3" strokeDasharray="9 7" />}
            {faces.map((f, i) => <path key={i} d={f.d} fill={f.f} stroke="#1d4ed8" strokeWidth={f.w} strokeLinejoin="round" />)}
            {cells && <path d={cells} stroke="#93b8fb" strokeWidth="1.5" fill="none" />}
            {dim && <path d={dim} stroke="#b45309" strokeWidth="4" strokeLinecap="round" fill="none" />}
            {labs.map((l, i) => <Lab key={i} {...l} />)}
            <circle cx={hx} cy={hy} r="22" fill="#2563eb" opacity="0.18" />
            <circle cx={hx} cy={hy} r="11" fill="#2563eb" stroke="#fff" strokeWidth="3" />
          </svg>
        </div>
        <div className="grid grid-cols-2 gap-2">{stats.map(([l, v, n, c]) => <Readout key={l} label={l} value={v} note={n} color={c} />)}</div>
      </>}
      side={
        <div className="flex flex-col gap-3">
          {P || Tr ? <>
            <SimSlider label={P ? "Width" : "Base"} value={s.w} min={1} max={MAX.w} onChange={(w) => set({ w })} />
            <SimSlider label="Height" value={s.h} min={1} max={MAX.h} onChange={(h) => set({ h })} />
          </> : Ci ? (
            <SimSlider label="Radius" value={s.r} min={1} max={MAX.r} onChange={(r) => set({ r })} />
          ) : <>
            <SimSlider label="Length" value={s.l} min={1} max={MAX.l} onChange={(l) => set({ l })} />
            <SimSlider label="Width" value={s.d} min={1} max={MAX.d} onChange={(d) => set({ d })} />
            <SimSlider label="Height" value={s.t} min={1} max={MAX.t} onChange={(t) => set({ t })} />
          </>}
          <button type="button" onClick={() => setS(double(s))} disabled={!can} className="btn btn-secondary min-h-[46px] justify-center text-[15px] disabled:opacity-45">
            <Maximize2 className="size-4" aria-hidden="true" />{can ? (Ci ? "Double the radius" : "Double every side") : "Too big to double"}
          </button>
          <div aria-live="polite">{s.old && <p className="rounded-xl bg-[#f0f6ff] px-3.5 py-2.5 text-[15px]">{compare(s)}</p>}</div>
        </div>
      }
    />
  );
}

const sides = (s: ShapeState) => (s.mode === "circle" ? [s.r] : s.mode === "box" ? [s.l, s.d, s.t] : [s.w, s.h]);
