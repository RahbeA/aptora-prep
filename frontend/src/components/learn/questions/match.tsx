import { useRef, useState, type PointerEvent } from "react";
import { describeLine, MiniGraph, parseLine } from "../graphing";
import { Say } from "./parts";
import { int, list, obj, str, type KindDef, type KindProps } from "./types";

/** The right column arrives shuffled as {id, text}. The id is opaque (it says nothing about the key); pairs are
 * [left index, right id] and the server maps ids back. Plain strings (the course kit) keep their position as id. */
const read = (q: KindProps["q"]) => ({
  left: list(q.data.left).map(str),
  right: list(q.data.right).map((x, i) => (typeof x === "string" ? { id: i, text: x } : { id: int(obj(x).id) ?? i, text: str(obj(x).text) })),
});

/** {left: right} from a pairs list. */
const toMap = (v: unknown) => {
  const m: Record<number, number> = {};
  for (const p of list(v)) {
    const [l, r] = list(p).map(int);
    if (l !== null && r !== null) m[l] = r;
  }
  return m;
};
const toPairs = (m: Record<number, number>) => Object.entries(m).map(([l, r]) => [Number(l), r]);

function Match({ q, value, onChange, locked, reveal }: KindProps) {
  const d = read(q);
  const m = toMap((reveal ? reveal.response : value)?.pairs);
  const key = reveal ? toMap(reveal.solution?.pairs) : null;
  const [sel, setSel] = useState<number | null>(null);
  const [drag, setDrag] = useState<{ i: number; x: number; y: number } | null>(null);
  const g = useRef<{ i: number; x: number; y: number; live: boolean } | null>(null);
  const skip = useRef(false);
  const lines = d.right.map((x) => parseLine(x.text));
  const letter = (id: number) => "ABCDEFGH"[Math.max(0, d.right.findIndex((x) => x.id === id))];
  const graphs = lines.length > 0 && lines.every(Boolean);
  const owner = (r: number) => {
    const k = Object.keys(m).find((l) => m[Number(l)] === r);
    return k === undefined ? null : Number(k);
  };
  const n = Object.keys(m).length;
  const pair = (l: number, r: number) => {
    const next = { ...m };
    for (const k of Object.keys(next)) if (next[Number(k)] === r) delete next[Number(k)];
    next[l] = r;
    onChange({ pairs: toPairs(next) });
    setSel(null);
    setDrag(null);
  };
  const tapRight = (r: number) => {
    if (locked) return;
    if (sel !== null) return pair(sel, r);
    const o = owner(r);
    if (o !== null) {
      const next = { ...m };
      delete next[o];
      onChange({ pairs: toPairs(next) });
      setSel(o);
    }
  };
  const down = (i: number) => (e: PointerEvent<HTMLButtonElement>) => {
    if (locked || (e.pointerType === "mouse" && e.button !== 0)) return;
    g.current = { i, x: e.clientX, y: e.clientY, live: false };
    e.currentTarget.setPointerCapture?.(e.pointerId); // a fast drag still reports its moves here
  };
  const move = (i: number) => (e: PointerEvent<HTMLButtonElement>) => {
    const s = g.current;
    if (!s || s.i !== i) return;
    const x = e.clientX - s.x;
    const y = e.clientY - s.y;
    if (s.live || Math.hypot(x, y) > 6) {
      s.live = true;
      setDrag({ i, x, y });
      setSel(i);
    }
  };
  const up = (i: number) => (e: PointerEvent<HTMLButtonElement>) => {
    const s = g.current;
    g.current = null;
    if (!s || !s.live) return;
    skip.current = true;
    const el = document.elementsFromPoint(e.clientX, e.clientY).map((x) => x.closest("[data-right]")).find(Boolean);
    if (el) pair(i, Number(el.getAttribute("data-right")));
    else {
      setDrag(null);
      setSel(null);
    }
  };
  const say = reveal
    ? "Each number shows which item you placed."
    : sel !== null
      ? `Now pick the match for ${d.left[sel]}.`
      : n === d.left.length
        ? "Everything is matched. Tap an item to change it."
        : `Tap an item, then tap its match. You can also drag. ${n} of ${d.left.length} matched.`;

  return (
    <div className="flex flex-col gap-3">
      <Say>{say}</Say>
      <div className="flex flex-col items-stretch gap-4 sm:flex-row sm:gap-6">
        <div className="grid grid-cols-2 content-start gap-2.5 sm:w-[260px] sm:shrink-0 sm:grid-cols-1">
          {d.left.map((t, i) => {
            const on = sel === i && !locked;
            const has = m[i] !== undefined;
            const dr = drag?.i === i;
            return (
              <button key={i} type="button" aria-pressed={on} disabled={locked && !reveal} onClick={() => {
                if (!locked && !skip.current) setSel(on ? null : i);
                skip.current = false;
              }} onPointerDown={down(i)} onPointerMove={move(i)} onPointerUp={up(i)} onPointerCancel={() => { g.current = null; setDrag(null); }}
                style={dr ? { transform: `translate(${drag.x}px, ${drag.y}px)` } : undefined}
                className={`relative flex min-h-[60px] touch-none select-none items-center gap-2.5 rounded-[14px] border-[1.5px] px-3 py-2 text-left text-navy ${locked ? "cursor-default" : "cursor-grab"} ${dr ? "z-10 shadow-[0_18px_32px_-14px_rgba(16,28,56,0.45)]" : ""} ${
                  on ? "border-blue-deep bg-sky" : has ? "border-slate-300 bg-canvas" : "border-slate-300 bg-white"}`}>
                <span className={`grid size-[30px] shrink-0 place-items-center rounded-full text-sm font-bold ${on || has ? "bg-blue-deep text-white" : "bg-[#eef4ff] text-blue-700"}`}>{i + 1}</span>
                <span className="flex min-w-0 flex-col">
                  <span className="font-display text-[17px] font-semibold sm:text-xl">{t}</span>
                  <span className="text-[13px] text-slate-600">{on ? "Pick a match" : has ? `Matched to ${graphs ? "graph " : ""}${letter(m[i])}` : ""}</span>
                </span>
              </button>
            );
          })}
        </div>
        <div className={`grid min-w-0 flex-1 gap-2.5 ${graphs ? "grid-cols-2" : "grid-cols-1"}`}>
          {d.right.map(({ id: r, text: t }, pos) => {
            const o = owner(r);
            const want = key ? Number(Object.keys(key).find((l) => key[Number(l)] === r) ?? -1) : -1;
            const isDecoy = key ? want < 0 : false;
            const ok = key ? (o === null ? isDecoy : o === want) : false;
            const invite = sel !== null && o === null && !locked;
            const label = key
              ? o === null ? (isDecoy ? "Not used" : `✕ Needs ${want + 1}`) : ok ? "✓ Correct" : isDecoy ? "✕ Not a match" : `✕ Needs ${want + 1}`
              : invite ? "Tap to match" : `${graphs ? "Graph " : ""}${"ABCDEFGH"[pos]}`;
            const line = lines[pos];
            const graded = key && !(o === null && isDecoy);
            return (
              <button key={r} type="button" data-right={r} onClick={() => tapRight(r)} disabled={locked && !reveal}
                aria-label={`${graphs ? "Graph" : "Choice"} ${"ABCDEFGH"[pos]}: ${graphs && line ? describeLine(line) : t}. ${o === null ? "Not matched" : `Matched to ${d.left[o]}`}${key ? `. ${label.replace(/[✓✕] /, "")}` : ""}`}
                className={`relative flex flex-col items-center gap-1.5 rounded-[14px] border-2 p-2.5 text-navy ${locked ? "cursor-default" : "cursor-pointer"} ${invite ? "border-dashed" : "border-solid"} ${
                  graded ? (ok ? "border-green-600 bg-green-50" : "border-red-500 bg-red-50") : invite ? "border-blue-deep bg-sky" : o !== null ? "border-blue-deep bg-white" : "border-slate-300 bg-white"}`}>
                {graphs && line ? <MiniGraph f={(x) => line.m * x + line.b} className="max-w-[140px] sm:max-w-[168px]" /> : <span className="w-full text-left font-display text-[17px] font-semibold">{t}</span>}
                <span className={`flex min-h-[30px] items-center gap-2 self-start text-sm font-semibold sm:self-center ${graded ? (ok ? "text-green-700" : "text-red-700") : invite ? "text-blue-700" : "text-slate-600"}`}>
                  {o !== null && <span className={`grid size-7 place-items-center rounded-full text-sm font-bold text-white ${graded ? (ok ? "bg-green-700" : "bg-red-600") : "bg-blue-deep"}`}>{o + 1}</span>}
                  {label}
                </span>
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}

export const match: KindDef = {
  kind: "match",
  kicker: "Matching",
  Component: Match,
  ready: (v, q) => Object.keys(toMap(v?.pairs)).length === read(q).left.length,
  head: (r, q) => {
    if (r.correct) return "Correct";
    const got = toMap(r.response.pairs);
    const want = toMap(r.solution?.pairs);
    const bad = read(q).left.filter((_, l) => got[l] !== want[l]).length;
    return bad === 1 ? "One match needs changing" : `${bad} matches need changing`;
  },
  showAnswer: false,
};
