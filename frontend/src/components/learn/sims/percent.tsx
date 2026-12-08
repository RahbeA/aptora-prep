import { useRef, useState, type PointerEvent } from "react";
import { fmt } from "./num";
import { arrowNudge, goalsOf, modesOf, num, Segmented, SimFrame, SimSlider, str, useNarrow } from "./frame";
import { money, part, pct, PERCENT_MODES, PERCENT_START, percentTest, perBlock, prices, sentence, type PercentMode, type PercentState } from "./percent.math";
import type { EngineProps } from "./types";

function startOf(c: Record<string, unknown>, modes: PercentMode[]): PercentState {
  const s = (c.start ?? {}) as Record<string, unknown>;
  const D = PERCENT_START;
  return {
    mode: modes.includes(s.mode as PercentMode) ? (s.mode as PercentMode) : modes[0],
    p: num(s.p, D.p), whole: num(s.whole, D.whole), up: num(s.up, D.up), down: num(s.down, D.down),
    blue: num(s.blue, D.blue), yellow: num(s.yellow, D.yellow), total: num(s.total, D.total),
  };
}

const w = (n: number) => `${(n / 2.25).toFixed(2)}%`; // $225 fills the change bars

/** Percent of a number, percent change, undoing a change, and ratios. */
export default function PercentSim({ config, title, prompt }: EngineProps) {
  const goals = goalsOf(config.goals);
  const modes = modesOf(PERCENT_MODES, config.modes);
  const [s, setS] = useState(() => startOf(config, modes));
  const set = (p: Partial<PercentState>) => setS((o) => ({ ...o, ...p }));
  const [box, ph] = useNarrow<HTMLDivElement>();
  const bar = useRef<HTMLDivElement>(null);
  const dragging = useRef(false);
  const fromX = (e: PointerEvent) => { const r = bar.current!.getBoundingClientRect(); set({ p: Math.max(0, Math.min(100, Math.round(((e.clientX - r.left) / r.width) * 20) * 5)) }); };
  const { eq, note } = sentence(s);
  const [p0, v1, v2] = prices(s);
  const each = perBlock(s);
  const tag = (bg: string, text: string) => (
    <div aria-hidden="true" className="relative h-10">
      <span className="absolute rounded-[10px] px-[11px] py-[5px] font-display text-xl font-extrabold leading-[1.3] tabular-nums text-white"
        style={{ left: `${s.p}%`, transform: `translateX(${s.p < 8 ? "0" : s.p > 92 ? "-100%" : "-50%"})`, background: bg }}>{text}</span>
    </div>
  );
  const row = (l: string, from: number, to: number, change: number) => {
    const up = to >= from, d = Math.abs(to - from);
    return (
      <div key={l} className="flex flex-col gap-1.5">
        <div className="flex items-baseline justify-between gap-2 text-[15px]"><span className="font-semibold">{l}</span><span className="font-display text-[22px] font-extrabold tabular-nums">{money(to)}</span></div>
        <div className="relative h-12 overflow-hidden rounded-xl bg-[#eef2f7]">
          <div className="absolute inset-y-0 left-0 rounded-l-xl bg-[#a9c5fb]" style={{ width: w(Math.min(from, to)) }} />
          {d > 0 && (
            <div className="absolute inset-y-0 box-border grid place-items-center whitespace-nowrap border-[2.5px] border-dashed text-sm font-bold"
              style={{ left: w(Math.min(from, to)), width: w(d), background: up ? "#dcfce7" : "#fee2e2", borderColor: up ? "#15803d" : "#dc2626", color: up ? "#166534" : "#b91c1c" }}>
              {d > (ph ? 40 : 16) ? `${up ? "+" : "−"}${money(d)}` : ""}
            </div>
          )}
        </div>
        <span className="text-sm text-slate-600">{change ? `${Math.abs(change)}% of ${money(from)} is ${money(d)}` : "No change"}</span>
      </div>
    );
  };

  return (
    <SimFrame title={title} prompt={prompt} goals={goals} test={(g) => percentTest(g, s)} onReset={() => setS(startOf(config, modes))}
      win={str(config.win, s.mode === "percent" ? "Percent means out of 100. Find the piece, then take that much of the whole." : s.mode === "change" ? "The second percent is taken from the new price, not the old one." : "Find one block first. Every part is just a number of blocks.")}
      visual={<>
        <Segmented label="Mode" value={s.mode} onChange={(mode) => set({ mode })}
          options={modes.map((m) => ({ value: m, label: m === "percent" ? (ph ? "Percent" : "Percent of a number") : m === "change" ? (ph ? "Change" : "Percent change") : "Ratio" }))} />
        <div ref={box} className={`flex flex-col rounded-2xl border border-line bg-white ${ph ? "p-3.5" : "p-5"} ${s.mode === "change" ? "gap-4" : "gap-2"}`}>
          {s.mode === "percent" && <>
            {tag("#2563eb", `${s.p}%`)}
            <div ref={bar} tabIndex={0} role="slider" aria-label="Percent" aria-valuemin={0} aria-valuemax={100} aria-valuenow={s.p} aria-valuetext={`${s.p}%, which is ${fmt(part(s))} of ${s.whole}`}
              onKeyDown={(e) => arrowNudge(e, (dx, dy) => set({ p: Math.max(0, Math.min(100, s.p + (dx || -dy) * 5)) }))}
              onPointerDown={(e) => { if (e.pointerType === "mouse" && e.button !== 0) return; dragging.current = true; e.currentTarget.setPointerCapture(e.pointerId); fromX(e); }}
              onPointerMove={(e) => { if (dragging.current) fromX(e); }} onPointerUp={() => { dragging.current = false; }}
              className="relative h-[84px] cursor-ew-resize touch-none select-none overflow-hidden rounded-2xl bg-[#e3ebf6]">
              <div className="absolute inset-y-0 left-0 bg-[#3478f6]" style={{ width: `${s.p}%` }} />
              <div className="absolute inset-0 flex">{Array.from({ length: 10 }, (_, i) => <span key={i} className="flex-1" style={{ borderRight: i < 9 ? "2px solid rgba(255,255,255,0.65)" : 0 }} />)}</div>
            </div>
            {tag("#101c38", fmt(part(s)))}
            <div className="flex justify-between text-sm font-semibold text-slate-600"><span>0% is 0</span><span>50% is {fmt(s.whole / 2)}</span><span>100% is {s.whole}</span></div>
          </>}
          {s.mode === "change" && <>
            <div className="flex flex-col gap-1.5">
              <div className="flex items-baseline justify-between gap-2 text-[15px]"><span className="font-semibold">Starting price</span><span className="font-display text-[22px] font-extrabold tabular-nums">{money(p0)}</span></div>
              <div className="relative h-12 overflow-hidden rounded-xl bg-[#eef2f7]"><div className="absolute inset-y-0 left-0 rounded-l-xl bg-[#a9c5fb]" style={{ width: w(100) }} /></div>
              <span className="text-sm text-slate-600">This is the first whole</span>
            </div>
            {row(`After ${pct(s.up)}`, p0, v1, s.up)}
            {row(`Then ${pct(s.down)}`, v1, v2, s.down)}
          </>}
          {s.mode === "ratio" && <>
            <div role="img" aria-label={`${eq}. ${note}.`} className="flex h-[104px] gap-1">
              {Array.from({ length: s.blue + s.yellow }, (_, i) => (
                <span key={i} className="grid min-w-0 flex-1 place-items-center rounded-[10px] font-display font-extrabold tabular-nums"
                  style={{ background: i < s.blue ? "#2563eb" : "#fbbf24", color: i < s.blue ? "#fff" : "#4a2204", fontSize: ph ? (s.blue + s.yellow > 8 ? 14 : 17) : 24 }}>
                  {ph && s.blue + s.yellow > 7 && !Number.isInteger(each) ? "" : fmt(each, 1)}
                </span>
              ))}
            </div>
            <div className="flex gap-1">
              {([[s.blue, ph ? "Blue" : "Blue paint", "#2563eb"], [s.yellow, ph ? "Yellow" : "Yellow paint", "#b45309"]] as const).map(([n, l, c]) => (
                <div key={l} className="flex min-w-0 flex-col pt-2" style={{ flex: `${n} 1 0`, borderTop: `4px solid ${c}` }}>
                  <span className="text-sm font-semibold text-slate-600">{l}</span>
                  <span className="font-display text-[26px] font-extrabold leading-tight tabular-nums">{fmt(each * n)}</span>
                </div>
              ))}
            </div>
          </>}
        </div>
        <div aria-live="polite" className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
          <span className="font-display text-[clamp(24px,2.6vw,30px)] font-extrabold tabular-nums">{eq}</span>
          <span className="text-[15px] text-slate-600">{note}</span>
        </div>
      </>}
      side={
        <div className="flex flex-col gap-3">
          {s.mode === "percent" ? <>
            <SimSlider label="Percent" value={s.p} min={0} max={100} step={5} onChange={(p) => set({ p })} show={(v) => `${v}%`} />
            <SimSlider label="Whole" value={s.whole} min={20} max={200} step={20} onChange={(whole) => set({ whole })} />
          </> : s.mode === "change" ? <>
            <SimSlider label="First change" value={s.up} min={-50} max={50} step={5} onChange={(up) => set({ up })} show={pct} />
            <SimSlider label="Second change" value={s.down} min={-50} max={50} step={5} onChange={(down) => set({ down })} show={pct} />
          </> : <>
            <SimSlider label="Blue blocks" value={s.blue} min={1} max={6} onChange={(blue) => set({ blue })} />
            <SimSlider label="Yellow blocks" value={s.yellow} min={1} max={6} onChange={(yellow) => set({ yellow })} />
            <SimSlider label="Total cups" value={s.total} min={10} max={60} step={5} onChange={(total) => set({ total })} />
          </>}
        </div>
      }
    />
  );
}
