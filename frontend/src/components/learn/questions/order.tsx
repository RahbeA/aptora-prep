import { ArrowDown, ArrowUp, Check, ChevronDown, ChevronUp, GripVertical } from "lucide-react";
import { useRef, useState, type PointerEvent } from "react";
import { Say } from "./parts";
import { int, list, obj, str, type KindDef, type KindProps } from "./types";

const items = (q: KindProps["q"]) => list(q.data.items).map((x) => ({ id: int(obj(x).id) ?? -1, text: str(obj(x).text) }));

/** Which cards are already in the right relative order: the longest run that only needs the others moved. */
export function inPlace(order: number[], solution: number[]) {
  const pos = order.map((id) => solution.indexOf(id));
  const len = pos.map(() => 1);
  const prev = pos.map(() => -1);
  pos.forEach((p, i) => {
    for (let j = 0; j < i; j++) if (pos[j] < p && len[j] + 1 > len[i]) {
      len[i] = len[j] + 1;
      prev[i] = j;
    }
  });
  const keep = new Set<number>();
  let k = len.indexOf(Math.max(0, ...len));
  while (k >= 0) {
    keep.add(order[k]);
    k = prev[k];
  }
  return keep;
}

function Order({ q, value, onChange, locked, reveal }: KindProps) {
  const all = items(q);
  const text = (id: number) => all.find((x) => x.id === id)?.text ?? "";
  const start = all.map((x) => x.id);
  const given = list((reveal ? reveal.response : value)?.order).map(int).filter((x): x is number => x !== null);
  const order = given.length === start.length ? given : start;
  const solution = reveal ? list(reveal.solution?.order).map(int).filter((x): x is number => x !== null) : [];
  const keep = reveal ? inPlace(order, solution) : null;
  const [say, setSay] = useState("Drag a card by its handle, or use the arrows.");
  const [drag, setDrag] = useState<{ id: number; dy: number } | null>(null);
  const grab = useRef<{ y: number; h: number } | null>(null);
  const root = useRef<HTMLDivElement>(null);
  const n = order.length;

  const move = (i: number, d: number) => {
    const j = i + d;
    if (locked || j < 0 || j >= n) return;
    const o = order.slice();
    [o[i], o[j]] = [o[j], o[i]];
    onChange({ order: o });
    setSay(`Moved ${text(order[i])} to position ${j + 1} of ${n}.`);
    // At the top or bottom the pressed button turns off; keep focus on the card's other arrow.
    if (j === 0 || j === n - 1) requestAnimationFrame(() => root.current?.querySelector<HTMLButtonElement>(`[data-move="${order[i]}:${-d}"]`)?.focus());
  };
  const down = (id: number) => (e: PointerEvent<HTMLSpanElement>) => {
    if (locked || (e.pointerType === "mouse" && e.button !== 0)) return;
    e.preventDefault(); // no text selection while dragging
    const row = e.currentTarget.closest("li");
    grab.current = { y: e.clientY, h: (row?.offsetHeight ?? 64) + 10 };
    e.currentTarget.setPointerCapture?.(e.pointerId);
    setDrag({ id, dy: 0 });
  };
  const onMove = (e: PointerEvent<HTMLSpanElement>) => {
    const g = grab.current;
    if (!drag || !g) return;
    let dy = e.clientY - g.y;
    const o = order.slice();
    const i = o.indexOf(drag.id);
    if (dy > g.h * 0.55 && i < n - 1) {
      [o[i], o[i + 1]] = [o[i + 1], o[i]];
      g.y += g.h;
      dy -= g.h;
      onChange({ order: o });
    } else if (dy < -g.h * 0.55 && i > 0) {
      [o[i], o[i - 1]] = [o[i - 1], o[i]];
      g.y -= g.h;
      dy += g.h;
      onChange({ order: o });
    }
    setDrag({ id: drag.id, dy });
  };
  const drop = () => {
    if (!drag) return;
    grab.current = null;
    setSay(`Moved ${text(drag.id)} to position ${order.indexOf(drag.id) + 1} of ${n}.`);
    setDrag(null);
  };

  return (
    <div ref={root} className="flex flex-col gap-2.5">
      <ol className="flex flex-col gap-2.5" aria-label="Cards in your order">
        {order.map((id, i) => {
          const dragging = drag?.id === id;
          const ok = keep?.has(id);
          const belongs = solution.indexOf(id);
          return (
            <li key={id} style={dragging ? { transform: `translateY(${drag.dy}px) rotate(-1deg)` } : undefined}
              className={`relative flex min-h-16 items-center gap-2.5 rounded-[14px] border-[1.5px] py-2 pl-3 pr-2.5 ${dragging ? "z-10 shadow-[0_18px_32px_-14px_rgba(16,28,56,0.45)]" : ""} ${
                keep ? (ok ? "border-green-600 bg-green-50" : "border-red-500 bg-red-50") : dragging ? "border-blue-deep bg-sky" : "border-slate-300 bg-white"}`}>
              <span className={`grid size-[30px] shrink-0 place-items-center rounded-full text-sm font-bold ${keep ? (ok ? "bg-green-700 text-white" : "bg-red-600 text-white") : "bg-[#eef4ff] text-blue-700"}`}>{i + 1}</span>
              <div className="min-w-0 flex-1">
                <span className="block font-display text-[17px] font-semibold leading-tight sm:text-xl">{text(id)}</span>
                {keep && !ok && <span className="text-[13px] font-semibold text-red-700">Belongs at step {belongs + 1}</span>}
                {keep && ok && <span className="sr-only">In the right place</span>}
                {dragging && <span className="text-[13px] font-semibold text-blue-deep">Moving</span>}
              </div>
              {!locked && (
                <div className="flex items-center gap-1">
                  <button type="button" onClick={() => move(i, -1)} disabled={i === 0} data-move={`${id}:-1`} aria-label={`Move ${text(id)} up`}
                    className="grid size-11 shrink-0 cursor-pointer place-items-center rounded-xl border border-slate-300 bg-white text-navy disabled:cursor-default disabled:opacity-35"><ChevronUp className="size-[19px]" aria-hidden="true" /></button>
                  <button type="button" onClick={() => move(i, 1)} disabled={i === n - 1} data-move={`${id}:1`} aria-label={`Move ${text(id)} down`}
                    className="grid size-11 shrink-0 cursor-pointer place-items-center rounded-xl border border-slate-300 bg-white text-navy disabled:cursor-default disabled:opacity-35"><ChevronDown className="size-[19px]" aria-hidden="true" /></button>
                  <span aria-hidden="true" onPointerDown={down(id)} onPointerMove={onMove} onPointerUp={drop} onPointerCancel={drop}
                    className="grid size-11 cursor-grab touch-none place-items-center text-slate-600"><GripVertical className="size-5" /></span>
                </div>
              )}
              {keep && (ok ? <Check className="size-[22px] shrink-0 text-green-700" aria-hidden="true" />
                : belongs > i ? <ArrowDown className="size-[22px] shrink-0 text-red-700" aria-hidden="true" /> : <ArrowUp className="size-[22px] shrink-0 text-red-700" aria-hidden="true" />)}
            </li>
          );
        })}
      </ol>
      {!locked && <Say>{value ? say : "Drag a card by its handle, or use the arrows. Move at least one card before you submit."}</Say>}
    </div>
  );
}

export const order: KindDef = {
  kind: "order",
  kicker: "Put the steps in order",
  Component: Order,
  ready: (v, q) => list(v?.order).length === items(q).length,
  head: (r, q) => {
    if (r.correct) return "Correct";
    const o = list(r.response.order).map(int).filter((x): x is number => x !== null);
    const sol = list(r.solution?.order).map(int).filter((x): x is number => x !== null);
    const miss = items(q).length - inPlace(o, sol).size;
    return miss === 1 ? "One card is out of place" : `${miss} cards are out of place`;
  },
  showAnswer: false,
};
