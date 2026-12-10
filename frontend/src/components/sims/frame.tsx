import { Circle, CircleCheck, Minus, Plus, RotateCcw } from "lucide-react";
import { createContext, useContext, useEffect, useRef, useState, type KeyboardEvent, type PointerEvent, type ReactNode } from "react";
import { Ace } from "../Ace";
import { fmt, snap, stick, type Goal, type When } from "./num";

/** The small heading over a sim's title. The lesson already labels its steps, so it passes "". */
export const SimKicker = createContext("SIMULATOR");

/**
 * The frame every simulator shares (the Sim boards): header, visual, controls, tasks, win message, reset.
 * Engines render their picture into `visual` and their controls into `side`; the frame owns the goal list.
 */
export function SimFrame({
  title, prompt, visual, side, goals, test, win, onReset, detail, onComplete,
}: {
  title: string;
  prompt: string;
  visual: ReactNode;
  side: ReactNode;
  goals: Goal[];
  test: (when: When) => boolean;
  win: string;
  onReset: () => void;
  /** Optional live detail after a goal, e.g. "2 of 3". */
  detail?: (when: When) => string;
  /** Called once, when every goal is done. */
  onComplete?: () => void;
}) {
  const kicker = useContext(SimKicker);
  const [done, setDone] = useState<boolean[]>(() => goals.map(() => false));
  const now = goals.map((g) => test(g.when));
  const key = now.map(Number).join("");
  useEffect(() => {
    setDone((d) => {
      const next = stick(d, now);
      return next.every((x, i) => x === d[i]) && next.length === d.length ? d : next;
    });
    // `key` captures `now`; the goals list doesn't change while the step is open.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);
  const all = goals.length > 0 && done.length === goals.length && done.every(Boolean);
  const completed = useRef(false);
  useEffect(() => {
    if (all && !completed.current) {
      completed.current = true;
      onComplete?.();
    }
  }, [all, onComplete]);

  return (
    <section className="@container flex w-full flex-col overflow-hidden rounded-[20px] border border-line bg-white max-sm:-mx-5 max-sm:w-[calc(100%+40px)] max-sm:rounded-none max-sm:border-x-0">
      <div className="flex flex-col gap-1.5 border-b border-line px-6 py-5 max-sm:px-4 max-sm:py-[18px]">
        {kicker && <p className="text-xs font-bold tracking-[0.06em] text-blue-deep">{kicker}</p>}
        <h2 className="text-balance font-display text-[clamp(22px,2.4vw,26px)] font-extrabold leading-tight tracking-[-0.02em]">{title}</h2>
        {prompt && <p className="text-sm leading-relaxed text-slate-600">{prompt}</p>}
      </div>
      <div className="flex flex-col @2xl:flex-row">
        <div className="flex min-w-0 flex-auto flex-col gap-3.5 bg-[#fbfcfe] p-4 @2xl:p-6">{visual}</div>
        <div className="flex min-w-0 flex-col gap-5 border-t border-line p-4 @2xl:w-[360px] @2xl:flex-none @2xl:border-l @2xl:border-t-0 @2xl:p-6">
          {side}
          {goals.length > 0 && (
            <div className="flex flex-col gap-2">
              <p className="text-xs font-bold tracking-[0.06em] text-slate-500">YOUR TASKS</p>
              <ul className="flex flex-col gap-2">
                {goals.map((g, i) => {
                  const ok = !!done[i];
                  const d = detail?.(g.when);
                  return (
                    <li key={i} className={`flex min-h-12 items-center gap-2.5 rounded-xl border px-3 py-2 ${ok ? "border-green-200 bg-green-50" : "border-line bg-white"}`}>
                      {ok ? <CircleCheck className="size-5 shrink-0 text-green-700" aria-hidden="true" /> : <Circle className="size-5 shrink-0 text-slate-500" aria-hidden="true" />}
                      <span className="flex-1 text-[15px] leading-snug">{g.text}{d ? <span className="text-slate-500"> · {d}</span> : null}</span>
                      <span className={`text-[13px] font-bold ${ok ? "text-green-700" : "text-slate-500"}`}>{ok ? "Done" : "To do"}</span>
                    </li>
                  );
                })}
              </ul>
            </div>
          )}
          <div aria-live="polite">
            {all && (
              <div className="flex items-center gap-3 rounded-[14px] bg-navy px-3.5 py-3 text-white">
                <Ace mood="cheer" label="Ace celebrating" className="size-12 shrink-0" />
                <p className="text-[15px] leading-snug">{win}</p>
              </div>
            )}
          </div>
          <button type="button" onClick={() => { setDone(goals.map(() => false)); completed.current = false; onReset(); }}
            className="inline-flex min-h-[46px] cursor-pointer items-center gap-2 self-start rounded-xl border border-slate-300 bg-white px-4 text-sm font-semibold text-navy hover:border-slate-400">
            <RotateCcw className="size-[15px]" aria-hidden="true" />Reset
          </button>
        </div>
      </div>
    </section>
  );
}

/** A value with a slider and − / + buttons, so every drag has a tap and keyboard way too. */
export function SimSlider({
  label, value, min, max, step = 1, onChange, show,
}: {
  label: string; value: number; min: number; max: number; step?: number; onChange: (v: number) => void; show?: (v: number) => string;
}) {
  const put = (v: number) => onChange(snap(v, step, min, max));
  const btn = "grid size-11 shrink-0 cursor-pointer place-items-center rounded-xl border border-slate-300 bg-white text-navy disabled:cursor-default disabled:opacity-40";
  return (
    <div className="flex flex-col gap-0.5">
      <div className="flex items-baseline justify-between gap-3 text-sm font-semibold text-slate-600">
        <span>{label}</span>
        <span className="font-display text-[22px] font-extrabold tabular-nums text-navy">{show ? show(value) : fmt(value)}</span>
      </div>
      <div className="flex items-center gap-2.5">
        <button type="button" className={btn} onClick={() => put(value - step)} disabled={value <= min} aria-label={`Decrease ${label}`}><Minus className="size-[18px]" aria-hidden="true" /></button>
        <input type="range" aria-label={label} aria-valuetext={show ? show(value) : fmt(value)} min={min} max={max} step={step} value={value}
          onChange={(e) => put(Number(e.target.value))} className="h-11 min-w-0 flex-1 cursor-pointer accent-blue-600" />
        <button type="button" className={btn} onClick={() => put(value + step)} disabled={value >= max} aria-label={`Increase ${label}`}><Plus className="size-[18px]" aria-hidden="true" /></button>
      </div>
    </div>
  );
}

/** A row of pressed/unpressed buttons: modes, views, symbols. */
export function Segmented<T extends string | number>({
  label, options, value, onChange, dark = true,
}: {
  label: string; options: { value: T; label: string; aria?: string }[]; value: T; onChange: (v: T) => void; dark?: boolean;
}) {
  if (options.length < 2) return null;
  return (
    <div role="group" aria-label={label} className={dark ? "flex flex-wrap gap-1.5 self-start rounded-[14px] bg-[#eef2f7] p-1" : "grid gap-2"}
      style={dark ? undefined : { gridTemplateColumns: `repeat(${options.length}, minmax(0, 1fr))` }}>
      {options.map((o) => {
        const on = o.value === value;
        return (
          <button key={String(o.value)} type="button" onClick={() => onChange(o.value)} aria-pressed={on} aria-label={o.aria}
            className={dark
              ? `min-h-11 cursor-pointer rounded-[10px] px-4 text-sm font-semibold ${on ? "bg-navy text-white" : "text-slate-600"}`
              : `min-h-11 cursor-pointer rounded-xl border-[1.5px] text-[15px] font-semibold text-navy ${on ? "border-blue-600 bg-[#f0f6ff]" : "border-slate-300 bg-white"}`}>
            {o.label}
          </button>
        );
      })}
    </div>
  );
}

/** The picture area's card. */
export const Stage = ({ children, className = "" }: { children: ReactNode; className?: string }) => (
  <div className={`w-full overflow-hidden rounded-2xl border-[1.5px] border-slate-300 bg-white ${className}`}>{children}</div>
);

/** A small read-out tile: label, big value, note. */
export const Readout = ({ label, value, note, color = "#101c38" }: { label: string; value: string; note?: string; color?: string }) => (
  <div className="rounded-[14px] border-[1.5px] bg-white px-3 py-2.5" style={{ borderColor: color }}>
    <span className="text-sm font-bold" style={{ color }}>{label}</span>
    <p aria-live="polite" className="font-display text-2xl font-extrabold leading-[30px] tabular-nums">{value}</p>
    {note && <span className="text-[13px] text-slate-600">{note}</span>}
  </div>
);

/**
 * Pointer drags on an SVG in viewBox units. `onDown` returns false to ignore a press (missed the handle);
 * `onMove` gets every move while dragging. Text selection and page scroll are held off while dragging.
 */
export function useSvgDrag(vw: number, vh: number, onDown: (p: [number, number]) => boolean, onMove: (p: [number, number]) => void) {
  const ref = useRef<SVGSVGElement>(null);
  const dragging = useRef(false);
  const at = (e: PointerEvent): [number, number] => {
    const b = ref.current!.getBoundingClientRect();
    return [((e.clientX - b.left) / b.width) * vw, ((e.clientY - b.top) / b.height) * vh];
  };
  return {
    ref,
    onPointerDown: (e: PointerEvent<SVGSVGElement>) => {
      if (e.pointerType === "mouse" && e.button !== 0) return;
      if (!onDown(at(e))) return;
      e.preventDefault();
      dragging.current = true;
      try { e.currentTarget.setPointerCapture(e.pointerId); } catch { /* capture is a nicety */ }
    },
    onPointerMove: (e: PointerEvent<SVGSVGElement>) => { if (dragging.current) onMove(at(e)); },
    onPointerUp: () => { dragging.current = false; },
    onPointerCancel: () => { dragging.current = false; },
  };
}

/** True while the picture box is narrower than `px`: the phone layout of a sim (about 343px on a phone, 570 on a desktop lesson). */
export function useNarrow<T extends HTMLElement>(px = 480) {
  const ref = useRef<T>(null);
  const [narrow, setNarrow] = useState(() => typeof window !== "undefined" && window.innerWidth < 640);
  useEffect(() => {
    const el = ref.current;
    if (!el || typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(([e]) => { if (e.contentRect.width) setNarrow(e.contentRect.width < px); });
    ro.observe(el);
    return () => ro.disconnect();
  }, [px]);
  return [ref, narrow] as const;
}

/** Arrow keys as a nudge [dx, dy]; returns true when it handled the key. */
export function arrowNudge(e: KeyboardEvent, nudge: (dx: number, dy: number) => void, step = 1): boolean {
  const k = ({ ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step] } as Record<string, [number, number]>)[e.key];
  if (!k) return false;
  e.preventDefault();
  nudge(k[0], k[1]);
  return true;
}

/** Read a typed config value with a fallback. */
export const num = (v: unknown, d: number) => (typeof v === "number" && Number.isFinite(v) ? v : d);
export const str = (v: unknown, d: string) => (typeof v === "string" && v.trim() ? v : d);
export const goalsOf = (v: unknown): Goal[] =>
  Array.isArray(v) ? v.filter((g): g is Goal => !!g && typeof g === "object" && typeof (g as Goal).text === "string" && !!(g as Goal).when && typeof (g as Goal).when === "object") : [];
/** The modes to show: the config's (in the engine's order) or all of them. */
export function modesOf<T extends string>(all: readonly T[], v: unknown): T[] {
  const want = Array.isArray(v) ? v.filter((m): m is T => all.includes(m as T)) : [];
  return want.length ? all.filter((m) => want.includes(m)) : [...all];
}
