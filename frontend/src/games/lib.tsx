/** Pieces all five arcade games share: the frame loop, width check, scoring, header, answers and finish tiles. */
import { Check, X, type LucideIcon } from "lucide-react";
import { useCallback, useEffect, useReducer, useRef, useState, type ReactNode } from "react";
import { playSound } from "../lib/sound";
import { SkillLog } from "./skills";
import type { GameResult, Missed, Question } from "./types";

export const f1 = (n: number) => n.toFixed(1);
export const clamp = (n: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, n));
export const clock = (s: number) => `${Math.floor(s / 60)}:${String(Math.max(0, s) % 60).padStart(2, "0")}`;

/** Calls `step(seconds since last frame)` while `on`. Frames are capped at 50ms, so a hidden tab pauses instead of jumping. */
export function useFrame(on: boolean, step: (dt: number) => void) {
  const latest = useRef(step);
  useEffect(() => { latest.current = step; });
  useEffect(() => {
    if (!on) return;
    let id = 0;
    let last = performance.now();
    const tick = (now: number) => {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      id = requestAnimationFrame(tick);
      latest.current(dt);
    };
    id = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(id);
  }, [on]);
}

/** The system setting or Settings > Reduce motion. Games still move, but extra effects like speed lines are left out. */
export const reducedMotion = () => document.documentElement.classList.contains("reduce-motion") || window.matchMedia("(prefers-reduced-motion: reduce)").matches;

export const useRepaint = () => useReducer((n: number) => n + 1, 0)[1];

/** True when the game itself is under 640px wide. Measures the element, not the window. */
export function useNarrow() {
  const [narrow, setNarrow] = useState(() => window.innerWidth < 640);
  const ob = useRef<ResizeObserver>(null);
  const ref = useCallback((el: HTMLElement | null) => {
    ob.current?.disconnect();
    if (!el) return;
    ob.current = new ResizeObserver(([e]) => setNarrow(e.contentRect.width < 640));
    ob.current.observe(el);
  }, []);
  return [ref, narrow] as const;
}

/** One timer at a time, cleared on unmount. */
export function useLater() {
  const t = useRef<ReturnType<typeof setTimeout>>(undefined);
  useEffect(() => () => clearTimeout(t.current), []);
  return useCallback((ms: number, fn: () => void) => { clearTimeout(t.current); t.current = setTimeout(fn, ms); }, []);
}

/**
 * Keeps score the way the server checks it: 100 points a right answer, times a streak multiplier capped at 4
 * (MAX_POINTS_PER_ANSWER = 400 in backend/learning/content/games.py). Change one and you have to change the other.
 */
export class Tally {
  score = 0; correct = 0; answered = 0; streak = 0; bestStreak = 0; missed: Missed[] = [];
  private t0 = Date.now();
  private log = new SkillLog();
  /** `skillOk` is what the knowledge model hears; it defaults to `ok` (Beat Ace scores the round but reports the answer). */
  add(q: Question, ok: boolean, skillOk = ok) {
    this.answered++;
    this.log.add(q.skill, skillOk, q.choices ?? q.options.length);
    if (ok) {
      this.correct++;
      this.streak++;
      this.bestStreak = Math.max(this.bestStreak, this.streak);
      this.score += 100 * Math.min(4, 1 + Math.floor(this.streak / 3));
    } else {
      this.streak = 0;
      this.missed.push({ text: q.text, answer: q.options[q.answer], why: q.why });
    }
    playSound(ok ? "correct" : "wrong");
  }
  get accuracy() { return this.answered ? Math.round((100 * this.correct) / this.answered) : 0; }
  private done = false;
  /** Safe to call from every frame: only the first call gets through. */
  finish(won: boolean, onFinish?: (r: GameResult) => void) {
    if (this.done) return;
    this.done = true;
    if (won) playSound("win");
    const { score, correct, answered, bestStreak, missed } = this;
    onFinish?.({ score, correct, answered, bestStreak, missed, won, seconds: Math.round((Date.now() - this.t0) / 1000), results: this.log.results });
  }
}

export function Header({ title, onExit, children }: { title: string; onExit?: () => void; children?: ReactNode }) {
  return (
    <header className="flex min-h-16 shrink-0 items-center gap-2 border-b border-line bg-white px-4 py-2">
      <button type="button" aria-label="Leave game" onClick={onExit} className="grid size-11 shrink-0 cursor-pointer place-items-center rounded-xl border border-slate-300 bg-white"><X className="size-[18px]" aria-hidden="true" /></button>
      <span className="min-w-0 flex-1 truncate font-display text-[17px] font-bold">{title}</span>
      {children}
    </header>
  );
}

export function Chip({ icon: Icon, label, tone, fill, children }: { icon: LucideIcon; label: string; tone: string; fill?: boolean; children: ReactNode }) {
  return (
    <span role="img" aria-label={label} className="inline-flex h-10 items-center gap-1.5 whitespace-nowrap rounded-full border-[1.5px] border-line bg-white px-[11px] font-display text-[15px] font-extrabold tabular-nums">
      <Icon className={`size-[17px] ${tone}`} fill={fill ? "currentColor" : "none"} aria-hidden="true" />{children}
    </span>
  );
}

/** Four answers. Right and wrong are shown with an icon and a word, not only a color. */
export function Answers({ q, picked, onPick }: { q: Question; picked: number | null; onPick: (i: number) => void }) {
  const done = picked !== null;
  return (
    <div className="grid grid-cols-2 gap-2.5">
      {q.options.map((o, i) => {
        const good = done && i === q.answer;
        const bad = done && i === picked && !good;
        return (
          <button key={i} type="button" aria-pressed={i === picked} disabled={done} onClick={() => onPick(i)}
            className={`flex min-h-16 flex-wrap items-center gap-x-3 gap-y-1 rounded-[14px] border-2 px-3.5 py-2.5 text-left text-[19px] font-semibold text-navy ${done ? "" : "cursor-pointer hover:border-blue"} ${good ? "border-green-600 bg-green-50" : bad ? "border-red-500 bg-red-50" : "border-slate-300 bg-white"}`}>
            <span className={`grid size-[30px] shrink-0 place-items-center rounded-full border-[1.5px] text-[13px] font-bold ${good ? "border-green-700 bg-green-700 text-white" : bad ? "border-red-600 bg-red-600 text-white" : "border-slate-300 text-slate-600"}`}>
              {good ? <Check className="size-4" strokeWidth={3} aria-hidden="true" /> : bad ? <X className="size-4" strokeWidth={3} aria-hidden="true" /> : "ABCD"[i]}
            </span>
            {o}
            {(good || bad) && <span className="text-[13px] text-slate-600">{good ? "Correct" : "Your answer"}</span>}
          </button>
        );
      })}
    </div>
  );
}

export function Pill({ icon: Icon, tone, children }: { icon: LucideIcon; tone: "good" | "bad" | "gold" | "sky"; children: ReactNode }) {
  const c = { good: "bg-green-100 text-green-800", bad: "bg-red-100 text-red-700", gold: "bg-amber-50 text-amber-800", sky: "bg-sky-100 text-sky-800" }[tone];
  return <span className={`inline-flex items-center gap-[7px] self-start rounded-full px-3 py-1.5 text-sm font-bold ${c}`}><Icon className="size-4" aria-hidden="true" />{children}</span>;
}

export function Tiles({ items, xp }: { items: [string, string][]; xp?: number | null }) {
  const all = typeof xp === "number" ? [...items, ["XP", `+${xp}`] as [string, string]] : items;
  return (
    <div className="flex w-full gap-2">
      {all.map(([l, v]) => (
        <div key={l} className="flex-1 rounded-2xl border border-line bg-white p-3"><p className="text-[13px] text-slate-600">{l}</p><p className="mt-0.5 font-display text-[22px] font-extrabold tabular-nums">{v}</p></div>
      ))}
    </div>
  );
}

export const BIG = "btn btn-primary min-h-[52px] rounded-[14px] px-6 text-[17px] font-bold shadow-[0_4px_0_#1b46a8]";
export const ROOT = "flex min-h-svh flex-col bg-canvas text-navy";
