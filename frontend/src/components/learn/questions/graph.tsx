import { ArrowDown, ArrowLeft, ArrowRight, ArrowUp } from "lucide-react";
import { useRef, useState, type KeyboardEvent, type PointerEvent } from "react";
import { graphFn, MiniGraph } from "../graphing";
import { Badge, MarkNote, useRadioKeys, type Mark } from "./parts";
import { fmt, int, list, num, obj, str, type KindDef, type KindProps } from "./types";

type Pt = [number, number];
const SIZE = 440;
const PAD = 20;

function grid(q: KindProps["q"]) {
  const g = obj(q.data.grid);
  const xmin = num(g.xmin) ?? -5, xmax = num(g.xmax) ?? 5, ymin = num(g.ymin) ?? -5, ymax = num(g.ymax) ?? 5;
  return { xmin, xmax, ymin, ymax, step: num(g.step) && num(g.step)! > 0 ? num(g.step)! : 1 };
}
const mode = (q: KindProps["q"]) => (["point", "line", "pick_graph"].includes(str(q.data.mode)) ? str(q.data.mode) : "point") as "point" | "line" | "pick_graph";
const maxPoints = (q: KindProps["q"]) => (mode(q) === "line" ? 2 : Math.max(1, int(q.data.count) ?? 1));
const pts = (v: unknown): Pt[] => list(v).map((p) => list(p).map(num)).filter((p): p is Pt => p.length === 2 && p[0] !== null && p[1] !== null);
const pr = (p?: Pt) => (p ? `(${fmt(p[0])}, ${fmt(p[1])})` : "Not placed");

/** A readable list of label positions, about five per axis, on multiples of the step. */
function ticks(min: number, max: number, step: number) {
  let s = step;
  while ((max - min) / s > 6) s *= 2;
  const out: number[] = [];
  for (let v = Math.ceil(min / s) * s; v <= max + 1e-9; v += s) if (Math.abs(v) > 1e-9) out.push(Math.round(v * 1000) / 1000);
  return out;
}

function Plane({ q, value, onChange, locked, reveal }: KindProps) {
  const G = grid(q);
  const line = mode(q) === "line";
  const max = maxPoints(q);
  const mine = pts((reveal ? reveal.response : value)?.points).slice(0, max);
  const [active, setActive] = useState(0);
  const svg = useRef<SVGSVGElement>(null);
  const dragging = useRef<number | null>(null);
  const W = SIZE - PAD * 2;
  const X = (x: number) => PAD + ((x - G.xmin) / (G.xmax - G.xmin)) * W;
  const Y = (y: number) => PAD + W - ((y - G.ymin) / (G.ymax - G.ymin)) * W;
  const snap = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, Math.round(v / G.step) * G.step));
  const at = (e: PointerEvent): Pt => {
    const r = svg.current!.getBoundingClientRect();
    const sx = ((e.clientX - r.left) / r.width) * SIZE;
    const sy = ((e.clientY - r.top) / r.height) * SIZE;
    return [snap(G.xmin + ((sx - PAD) / W) * (G.xmax - G.xmin), G.xmin, G.xmax), snap(G.ymin + ((PAD + W - sy) / W) * (G.ymax - G.ymin), G.ymin, G.ymax)];
  };
  const put = (i: number, p: Pt) => {
    const a = mine.slice();
    a[i] = p;
    onChange({ points: a.slice(0, max) });
    setActive(i);
  };
  const nearest = (p: Pt) => {
    let best = 0;
    let d = Infinity;
    mine.forEach((m, i) => {
      const e = Math.hypot(m[0] - p[0], m[1] - p[1]);
      if (e < d) {
        d = e;
        best = i;
      }
    });
    return mine.length < max && d > G.step * 1.6 ? mine.length : best;
  };
  const nudge = (dx: number, dy: number) => {
    if (locked) return;
    const i = Math.min(active, max - 1);
    const c = mine[i];
    if (!c) return put(mine.length, [snap(0, G.xmin, G.xmax), snap(0, G.ymin, G.ymax)]);
    put(i, [snap(c[0] + dx, G.xmin, G.xmax), snap(c[1] + dy, G.ymin, G.ymax)]);
  };
  const onKey = (e: KeyboardEvent) => {
    const k = { ArrowLeft: [-G.step, 0], ArrowRight: [G.step, 0], ArrowUp: [0, G.step], ArrowDown: [0, -G.step] }[e.key];
    if (k) {
      e.preventDefault();
      nudge(k[0], k[1]);
    }
  };

  const key = reveal ? pts(reveal.solution?.points) : [];
  const right = !!reveal?.correct;
  const you = reveal ? (right ? "#15803d" : "#dc2626") : "#2563eb";
  const through = (a: Pt, b: Pt) => {
    if (a[0] === b[0]) return `M${X(a[0])} ${PAD}V${PAD + W}`;
    const m = (b[1] - a[1]) / (b[0] - a[0]);
    const y = (x: number) => a[1] + m * (x - a[0]);
    return `M${X(G.xmin)} ${Y(y(G.xmin))}L${X(G.xmax)} ${Y(y(G.xmax))}`;
  };
  const gridLines: string[] = [];
  for (let x = Math.ceil(G.xmin / G.step) * G.step; x <= G.xmax + 1e-9; x += G.step) gridLines.push(`M${X(x)} ${PAD}V${PAD + W}`);
  for (let y = Math.ceil(G.ymin / G.step) * G.step; y <= G.ymax + 1e-9; y += G.step) gridLines.push(`M${PAD} ${Y(y)}H${PAD + W}`);
  const x0 = Math.min(Math.max(0, G.xmin), G.xmax);
  const y0 = Math.min(Math.max(0, G.ymin), G.ymax);
  const ready = mine.length === max;

  return (
    <div className="flex flex-wrap items-start gap-5">
      <div tabIndex={locked ? -1 : 0} role="application" onKeyDown={onKey}
        aria-label={`Coordinate grid, x from ${fmt(G.xmin)} to ${fmt(G.xmax)}, y from ${fmt(G.ymin)} to ${fmt(G.ymax)}. ${mine.length ? mine.map((p, i) => `${line ? `Point ${"AB"[i]} ` : ""}${pr(p)}`).join(", ") : "No points placed"}. Use the arrow keys to move ${line ? `point ${"AB"[Math.min(active, max - 1)]}` : "the point"} by ${fmt(G.step)}.`}
        className="min-w-0 max-w-[460px] flex-[1_1_320px] touch-none overflow-hidden rounded-2xl border-[1.5px] border-slate-300 bg-white focus-visible:outline-[3px] focus-visible:outline-offset-[3px] focus-visible:outline-blue-deep">
        <svg ref={svg} viewBox={`0 0 ${SIZE} ${SIZE}`} className={`block h-auto w-full touch-none select-none ${locked ? "" : "cursor-crosshair"}`}
          onPointerDown={(e) => {
            if (locked) return;
            const p = at(e);
            dragging.current = nearest(p);
            e.currentTarget.setPointerCapture?.(e.pointerId);
            put(dragging.current, p);
          }}
          onPointerMove={(e) => dragging.current !== null && !locked && put(dragging.current, at(e))}
          onPointerUp={() => (dragging.current = null)} onPointerCancel={() => (dragging.current = null)}>
          <defs><clipPath id={`plane-${q.id}`}><rect x={PAD} y={PAD} width={W} height={W} /></clipPath></defs>
          <path d={gridLines.join("")} stroke="#e2e8f0" strokeWidth="1" fill="none" />
          <path d={`M${PAD} ${Y(y0)}H${PAD + W}M${X(x0)} ${PAD}V${PAD + W}`} stroke="#101c38" strokeWidth="2" fill="none" />
          {ticks(G.xmin, G.xmax, G.step).map((t) => <text key={`x${t}`} x={X(t)} y={Y(y0) + 17} textAnchor="middle" fontSize="13" fill="#475569">{fmt(t)}</text>)}
          {ticks(G.ymin, G.ymax, G.step).map((t) => <text key={`y${t}`} x={X(x0) - 8} y={Y(t) + 5} textAnchor="end" fontSize="13" fill="#475569">{fmt(t)}</text>)}
          <text x={PAD + W - 6} y={Y(y0) - 10} fontSize="15" fontStyle="italic" fontFamily="Georgia,serif" fill="#101c38">x</text>
          <text x={X(x0) + 10} y={PAD + 4} fontSize="15" fontStyle="italic" fontFamily="Georgia,serif" fill="#101c38">y</text>
          {reveal && !right && line && key.length === 2 && <path d={through(key[0], key[1])} clipPath={`url(#plane-${q.id})`} stroke="#15803d" strokeWidth="3.5" fill="none" strokeLinecap="round" />}
          {line && mine.length === 2 && (mine[0][0] !== mine[1][0] || mine[0][1] !== mine[1][1]) && (
            <path d={through(mine[0], mine[1])} clipPath={`url(#plane-${q.id})`} stroke={you} strokeWidth="3.5" fill="none" strokeDasharray={reveal && !right ? "9 8" : undefined} strokeLinecap="round" />
          )}
          {reveal && !right && !line && key.map((p, i) => (
            <g key={`k${i}`}><circle cx={X(p[0])} cy={Y(p[1])} r="10" fill="#15803d" /><rect x={X(p[0]) + 14} y={Y(p[1]) - 34} width="150" height="26" rx="8" fill="#15803d" />
              <text x={X(p[0]) + 89} y={Y(p[1]) - 16} textAnchor="middle" fontSize="13" fontWeight="700" fill="#fff">✓ Answer {pr(p)}</text></g>
          ))}
          {mine.map((p, i) => (
            <g key={i}>
              <circle cx={X(p[0])} cy={Y(p[1])} r="20" fill={you} opacity="0.16" />
              {reveal && !right ? (
                <rect x={X(p[0]) - 9} y={Y(p[1]) - 9} width="18" height="18" fill={you} stroke="#fff" strokeWidth="2" transform={`rotate(45 ${X(p[0])} ${Y(p[1])})`} />
              ) : (
                <circle cx={X(p[0])} cy={Y(p[1])} r={line ? 12 : 10} fill={you} stroke={you} strokeWidth="3" />
              )}
              {line && <text x={X(p[0])} y={Y(p[1])} textAnchor="middle" dominantBaseline="central" fontSize="12" fontWeight="700" fill="#fff">{"AB"[i]}</text>}
            </g>
          ))}
          {reveal && (() => {
            const p = mine[mine.length - 1];
            if (!p) return null;
            const t = right ? "✓ Your answer, correct" : line ? "✕ Your line (dashed)" : `✕ Your point ${pr(p)}`;
            const w = t.length * 7.4 + 18;
            const gx = Math.max(4, Math.min(SIZE - w - 4, X(p[0]) - w - 14));
            const gy = Math.max(4, Math.min(SIZE - 30, Y(p[1]) + 16));
            return <g><rect x={gx} y={gy} width={w} height="26" rx="8" fill={you} /><text x={gx + w / 2} y={gy + 17.5} textAnchor="middle" fontSize="13" fontWeight="700" fill="#fff">{t}</text></g>;
          })()}
        </svg>
      </div>
      <div className="flex min-w-0 flex-[1_1_220px] flex-col gap-3.5">
        <div className="flex flex-wrap gap-2">
          {Array.from({ length: max }, (_, i) => {
            const on = !locked && max > 1 && active === i;
            return (
              <button key={i} type="button" aria-pressed={max > 1 ? on : undefined} disabled={locked} onClick={() => (mine[i] ? setActive(i) : put(mine.length, [snap(1, G.xmin, G.xmax), snap(1, G.ymin, G.ymax)]))}
                className={`flex min-h-16 flex-[1_1_100px] flex-col justify-center rounded-[14px] border-[1.5px] px-3.5 py-2 text-left text-navy ${locked ? "cursor-default" : "cursor-pointer"} ${on ? "border-blue-deep bg-sky" : "border-line bg-canvas"}`}>
                <span className="text-[13px] font-semibold text-slate-600">{line ? `Point ${"AB"[i]}` : max > 1 ? `Point ${i + 1}` : "Your point"}{on ? " · moving" : ""}</span>
                <span aria-live="polite" className="font-display text-2xl font-extrabold leading-tight tabular-nums">{mine[i] ? pr(mine[i]) : mine.length === i && !locked ? "Tap to place" : "Not placed"}</span>
              </button>
            );
          })}
        </div>
        {!locked && (
          <div className="flex flex-col gap-2.5">
            <div className="flex items-center gap-2">
              {([[ArrowLeft, "Move left", -G.step, 0], [ArrowRight, "Move right", G.step, 0], [ArrowUp, "Move up", 0, G.step], [ArrowDown, "Move down", 0, -G.step]] as const).map(([I, l, dx, dy]) => (
                <button key={l} type="button" aria-label={l} onClick={() => nudge(dx, dy)}
                  className="grid size-11 shrink-0 cursor-pointer place-items-center rounded-xl border border-slate-300 bg-white text-navy"><I className="size-[19px]" aria-hidden="true" /></button>
              ))}
            </div>
            <p className="text-sm leading-normal text-slate-600">
              {line && mine.length === 1 ? "Point A is down. Tap the grid to place point B. " : ""}
              Drag a point, or move it {fmt(G.step)} at a time with these buttons or your arrow keys.
              {line && ready && mine[0][0] === mine[1][0] && mine[0][1] === mine[1][1] ? " Move one point: a line needs two different points." : ""}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

function Pick({ q, value, onChange, locked, reveal }: KindProps) {
  const graphs = list(q.data.graphs).map((g) => graphFn(obj(g)));
  const picked = int(value?.choice);
  const given = reveal ? int(reveal.response.choice) : picked;
  const ans = reveal ? int(reveal.solution?.choice) : null;
  const pick = (i: number) => !locked && onChange({ choice: i });
  const keys = useRadioKeys(graphs.length, picked, pick, locked);
  return (
    <div role="radiogroup" aria-label="Graphs" className="grid grid-cols-2 gap-2.5 sm:grid-cols-[repeat(auto-fill,minmax(180px,1fr))]">
      {graphs.map((f, i) => {
        const m: Mark = reveal ? (i === ans ? "right" : i === given ? "wrong" : "none") : i === picked ? "selected" : "none";
        const note = m === "right" ? (i === given ? "Your answer, correct" : "Correct answer") : m === "wrong" ? "Your answer" : m === "selected" ? "Selected" : "";
        const g = obj(list(q.data.graphs)[i]);
        return (
          <button key={i} type="button" role="radio" aria-checked={i === picked} aria-label={`Graph ${"ABCDEFGH"[i]}${str(g.label) ? `: ${str(g.label)}` : ""}${note ? `. ${note}` : ""}`}
            ref={keys.ref(i)} tabIndex={keys.tabIndex(i)} onKeyDown={keys.onKeyDown(i)} onClick={() => pick(i)}
            className={`flex flex-col items-center gap-1.5 rounded-[14px] border-2 p-2.5 text-navy ${locked ? "cursor-default" : "cursor-pointer"} ${
              m === "right" ? "border-green-600 bg-green-50" : m === "wrong" ? "border-red-500 bg-red-50" : m === "selected" ? "border-blue-deep bg-sky" : "border-slate-300 bg-white"}`}>
            {f ? <MiniGraph f={f} tone={m === "right" ? "green" : m === "wrong" ? "red" : "blue"} dashed={m === "wrong"} className="max-w-[168px]" /> : <span className="p-6 text-sm text-slate-600">This graph can't be drawn.</span>}
            <span className="flex min-h-[30px] items-center gap-2 text-sm font-semibold">
              <Badge mark={m}>{"ABCDEFGH"[i]}</Badge><MarkNote mark={m}>{note || `Graph ${"ABCDEFGH"[i]}`}</MarkNote>
            </span>
          </button>
        );
      })}
    </div>
  );
}

function Graph(props: KindProps) {
  return mode(props.q) === "pick_graph" ? <Pick {...props} /> : <Plane {...props} />;
}

export const graph: KindDef = {
  kind: "graph",
  kicker: "Graph it",
  Component: Graph,
  ready: (v, q) => {
    if (mode(q) === "pick_graph") return int(v?.choice) !== null;
    const p = pts(v?.points);
    if (p.length !== maxPoints(q)) return false;
    return mode(q) !== "line" || p[0][0] !== p[1][0] || p[0][1] !== p[1][1];
  },
  showAnswer: true,
};
