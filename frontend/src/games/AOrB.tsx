import { Check, Flame, Play, RotateCcw, Star, Timer, X } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { Ace } from "../components/Ace";
import { useCountdown } from "./countdown";
import { toPair, useBank } from "./bank";
import { BIG, Chip, clock, Header, ROOT, Tally, Tiles, useLater, useNarrow, useRepaint } from "./lib";
import { A_OR_B, sentence, shuffle, type Pair } from "./quick";
import type { GameProps } from "./types";

export const TUNE = { seconds: 60, rightMs: 450, missMs: 1700 };
const mult = (streak: number) => Math.min(4, 1 + Math.floor(streak / 3));

/** Two answers, 60 seconds. Three in a row raises the multiplier. A miss shows the fix before the next one loads. */
export function AOrB({ onFinish, onExit, xp }: GameProps) {
  const [root, phone] = useNarrow();
  const bank = useBank("a-or-b");
  const [screen, setScreen] = useState<"ready" | "play" | "over">("ready");
  const [deck, setDeck] = useState<Pair[]>(A_OR_B);
  const [n, setN] = useState(0);
  const [picked, setPicked] = useState<number | null>(null);
  const left = useRef(TUNE.seconds);
  const tally = useRef(new Tally());
  const paint = useRepaint();
  const later = useLater();
  const t = tally.current;
  const q = deck[n % deck.length];
  const done = picked !== null;

  useCountdown(screen === "play", (dt) => {
    const before = Math.ceil(left.current);
    left.current = Math.max(0, left.current - dt);
    if (left.current <= 0) { setScreen("over"); t.finish(t.correct > 0 && t.accuracy >= 50, onFinish); }
    if (Math.ceil(left.current) !== before) paint();
  });

  const start = () => {
    setDeck(shuffle([...A_OR_B, ...(bank ?? []).map(toPair)]));
    left.current = TUNE.seconds;
    tally.current = new Tally();
    setN(0);
    setPicked(null);
    setScreen("play");
  };
  const pick = (i: number) => {
    if (done || screen !== "play" || left.current <= 0) return;
    const ok = i === q.answer;
    t.add(q, ok);
    setPicked(i);
    later(ok ? TUNE.rightMs : TUNE.missMs, () => { setPicked(null); setN((x) => x + 1); });
  };
  const keys = useRef(pick);
  useEffect(() => { keys.current = pick; });
  useEffect(() => {
    if (screen !== "play") return;
    const on = (e: KeyboardEvent) => {
      const i = { ArrowLeft: 0, a: 0, A: 0, ArrowRight: 1, b: 1, B: 1 }[e.key];
      if (i === undefined || e.metaKey || e.ctrlKey || e.altKey) return;
      e.preventDefault();
      keys.current(i);
    };
    window.addEventListener("keydown", on);
    return () => window.removeEventListener("keydown", on);
  }, [screen]);

  const m = mult(t.streak);
  const pips = m === 4 ? 3 : t.streak % 3;
  const size = useMemo(() => (q.text.length <= 14 ? (phone ? "text-[42px]" : "text-[60px]") : q.text.length <= 30 ? (phone ? "text-[30px]" : "text-[42px]") : (phone ? "text-[22px]" : "text-[30px]")), [q.text, phone]);
  const low = screen === "play" && left.current <= 10;
  const misses = t.answered - t.correct;

  return (
    <div ref={root} className={ROOT}>
      <Header title="A or B" onExit={onExit}>
        {screen !== "ready" && <Chip icon={Timer} label={`${Math.ceil(left.current)} seconds left`} tone={low ? "text-amber-600" : "text-blue-deep"}>{clock(Math.ceil(left.current))}</Chip>}
        <Chip icon={Star} label={`${t.score} points`} tone="text-amber-500" fill>{t.score.toLocaleString("en-US")}</Chip>
      </Header>
      {screen === "play" && (
        <>
          <div role="img" aria-label={`${Math.ceil(left.current)} seconds left`} className="h-2 shrink-0 bg-slate-200">
            <div className={`h-full ${low ? "bg-amber-500" : "bg-blue"}`} style={{ width: `${(left.current / TUNE.seconds) * 100}%` }} />
          </div>
          <main className={`flex flex-1 flex-col items-center ${phone ? "gap-3.5 px-4 pb-6 pt-3.5" : "gap-[18px] px-10 pb-5 pt-6"}`}>
            <div className="flex w-full max-w-[760px] items-center justify-center gap-3">
              <span className={`inline-flex min-h-10 items-center gap-[7px] rounded-full px-3.5 font-display text-lg font-extrabold tabular-nums ${m > 1 ? "bg-navy text-amber-300" : "border border-line bg-white text-slate-600"}`}>
                <Flame className="size-[18px]" aria-hidden="true" />{m}x points
              </span>
              <span aria-hidden="true" className="flex gap-1">{[0, 1, 2].map((i) => <span key={i} className={`h-2 w-[22px] rounded ${i < pips ? "bg-amber-500" : "bg-slate-300"}`} />)}</span>
              <span className="text-sm text-slate-600">{m === 4 ? "Top streak" : `${3 - (t.streak % 3)} more for ${m + 1}x`}</span>
            </div>
            <div className={`flex w-full max-w-[760px] flex-1 flex-col items-center justify-center gap-1.5 rounded-3xl bg-navy bg-[radial-gradient(rgba(147,197,253,0.14)_1.5px,transparent_1.5px)] bg-size-[22px_22px] p-5 text-center text-white ${phone ? "min-h-[170px]" : "min-h-[200px]"}`}>
              <span className="text-[15px] font-semibold text-[#93c5fd]">{q.ask}</span>
              <span className={`font-display font-extrabold leading-[1.15] tracking-[-0.02em] ${size}`}>{q.text}</span>
            </div>
            <div className={`grid w-full max-w-[760px] gap-3 ${phone ? "grid-cols-1" : "grid-cols-2"}`}>
              {q.options.map((o, i) => {
                const good = done && i === q.answer;
                const bad = done && i === picked && !good;
                return (
                  <button key={i} type="button" onClick={() => pick(i)} aria-disabled={done} aria-label={`${"AB"[i]}: ${o}${good ? ", correct" : bad ? ", your answer" : ""}`}
                    className={`flex items-center gap-4 rounded-[22px] border-[3px] px-5 py-3 text-left text-navy ${phone ? "min-h-[112px]" : "min-h-[132px]"} ${done ? "" : "cursor-pointer hover:border-blue"} ${good ? "border-green-600 bg-green-50 shadow-[0_5px_0_#86d3a0]" : bad ? "border-red-500 bg-red-50 shadow-[0_5px_0_#f3b4b4]" : "border-slate-300 bg-white shadow-[0_5px_0_#cbd5e1]"}`}>
                    <span className={`grid size-[52px] shrink-0 place-items-center rounded-2xl font-display text-[26px] font-extrabold text-white ${good ? "bg-green-700" : bad ? "bg-red-600" : i ? "bg-navy" : "bg-blue"}`}>
                      {good ? <Check className="size-7" strokeWidth={3} aria-hidden="true" /> : bad ? <X className="size-7" strokeWidth={3} aria-hidden="true" /> : "AB"[i]}
                    </span>
                    <span className="flex min-w-0 flex-1 flex-col">
                      <span className={`font-display font-bold leading-tight ${phone ? "text-[28px]" : "text-[32px]"}`}>{o}</span>
                      {(good || bad) && <span className={`text-sm font-bold ${good ? "text-green-700" : "text-red-700"}`}>{good ? (picked === i ? `Right, +${100 * mult(t.streak)}` : "This one") : "Not this one"}</span>}
                    </span>
                  </button>
                );
              })}
            </div>
            <p aria-live="polite" className="min-h-6 max-w-[760px] text-center text-[15px] leading-normal text-slate-700">{done && picked !== q.answer ? q.why : ""}</p>
            {!phone && <p className="text-sm text-slate-600">On a keyboard, press A or B, or the left and right arrows.</p>}
          </main>
        </>
      )}
      {screen === "ready" && (
        <main className="flex flex-1 flex-col items-center justify-center gap-4 px-5 py-8 text-center">
          <Ace skin="student" mood="excited" intro="hop" track={false} className="size-[130px]" />
          <h1 className="text-[34px] font-extrabold tracking-[-0.02em]">A or B</h1>
          <p className="max-w-[420px] text-[17px] leading-normal text-slate-600">Two answers, one is right. Get as many as you can in 60 seconds. Three in a row doubles your points.</p>
          <button type="button" onClick={start} className={BIG}><Play className="size-[18px]" fill="currentColor" aria-hidden="true" />Start, 60 seconds</button>
        </main>
      )}
      {screen === "over" && (
        <main className="flex flex-1 flex-col items-center justify-center gap-4 px-5 py-8 text-center">
          <Ace skin="student" mood="proud" intro="celebrate" track={false} className="size-[110px]" />
          <h1 className="text-[34px] font-extrabold tracking-[-0.02em]">Time’s up</h1>
          <p className="font-display text-[52px] font-extrabold leading-none tabular-nums">{t.score.toLocaleString("en-US")}<span className="text-lg font-semibold text-slate-600"> points</span></p>
          <div className="w-full max-w-[480px]"><Tiles xp={xp} items={[["Accuracy", `${t.accuracy}%`], ["Best streak", String(t.bestStreak)]]} /></div>
          {misses > 0 && (
            <ul className="flex w-full max-w-[480px] flex-col gap-2 text-left">
              {t.missed.slice(0, 3).map((x, i) => <li key={i} className="rounded-2xl border border-line bg-white p-3 text-[15px]"><span className="font-bold">{sentence(x.text)}</span> Answer: <span className="font-bold">{x.answer}</span>. {x.why}</li>)}
            </ul>
          )}
          <div className="flex flex-wrap justify-center gap-2.5">
            <button type="button" onClick={start} className={BIG}><RotateCcw className="size-[18px]" aria-hidden="true" />Play again</button>
            <button type="button" onClick={onExit} className="btn btn-secondary min-h-[52px]">All games</button>
          </div>
        </main>
      )}
    </div>
  );
}
