import { Check, Flame, Play, RotateCcw, Star, Timer, X } from "lucide-react";
import { useRef, useState } from "react";
import { Ace } from "../components/Ace";
import { useCountdown } from "./countdown";
import { sprintPools, useBank } from "./bank";
import { Answers, BIG, Chip, clock, Header, ROOT, Tally, Tiles, useLater, useNarrow, useRepaint } from "./lib";
import { LEVELS, sentence, SPRINT } from "./quick";
import type { GameProps, Question } from "./types";

export const TUNE = { seconds: 90, perLevel: 3, streakBonus: 5, bonusSeconds: 10, rightMs: 550, missMs: 1500 };

/** 90 seconds. Every three right moves up a level, Easy to Expert. Five in a row adds 10 seconds. */
export function SpeedSprint({ onFinish, onExit, xp }: GameProps) {
  const [root, phone] = useNarrow();
  const bank = useBank("speed-sprint");
  const [screen, setScreen] = useState<"ready" | "play" | "over">("ready");
  const [picked, setPicked] = useState<number | null>(null);
  const [banner, setBanner] = useState<number | null>(null);
  const [bonus, setBonus] = useState(false);
  const pools = useRef<Question[][]>(SPRINT);
  const used = useRef([0, 0, 0, 0]);
  const [q, setQ] = useState<Question>(SPRINT[0][0]);
  const log = useRef<[number, boolean][]>([]);
  const left = useRef(TUNE.seconds);
  const tally = useRef(new Tally());
  const paint = useRepaint();
  const later = useLater();
  const t = tally.current;
  const level = Math.min(LEVELS.length - 1, Math.floor(t.correct / TUNE.perLevel));
  const done = picked !== null;

  useCountdown(screen === "play", (dt) => {
    const before = Math.ceil(left.current);
    left.current = Math.max(0, left.current - dt);
    if (left.current <= 0) { setScreen("over"); t.finish(t.correct >= TUNE.perLevel, onFinish); }
    if (Math.ceil(left.current) !== before) paint();
  });

  const draw = (lv: number) => {
    const pool = pools.current[lv];
    const next = pool[used.current[lv] % pool.length];
    used.current[lv]++;
    setQ(next);
  };
  const start = () => {
    pools.current = sprintPools(SPRINT, bank ?? []);
    used.current = [0, 0, 0, 0];
    log.current = [];
    left.current = TUNE.seconds;
    tally.current = new Tally();
    setPicked(null);
    setBanner(null);
    setBonus(false);
    const first = pools.current[0][0];
    used.current[0] = 1;
    setQ(first);
    setScreen("play");
  };
  const pick = (i: number) => {
    if (done || screen !== "play" || left.current <= 0) return;
    const ok = i === q.answer;
    setBanner(null);
    log.current.push([level, ok]);
    t.add(q, ok);
    const plus = ok && t.streak % TUNE.streakBonus === 0;
    if (plus) left.current += TUNE.bonusSeconds;
    setBonus(plus);
    setPicked(i);
    const nextLevel = Math.min(LEVELS.length - 1, Math.floor(t.correct / TUNE.perLevel));
    later(ok ? TUNE.rightMs : TUNE.missMs, () => {
      setPicked(null);
      setBanner(nextLevel > level ? nextLevel : null);
      draw(nextLevel);
    });
  };

  const fill = t.streak > 0 && t.streak % TUNE.streakBonus === 0 ? TUNE.streakBonus : t.streak % TUNE.streakBonus;
  const full = fill === TUNE.streakBonus;
  const low = screen === "play" && left.current <= 10;
  const reached = Math.min(LEVELS.length - 1, Math.floor(t.correct / TUNE.perLevel));
  const rows = LEVELS.map((name, lv) => [name, log.current.filter(([l]) => l === lv).map(([, ok]) => ok)] as const).filter(([, d]) => d.length);

  return (
    <div ref={root} className={ROOT}>
      <Header title="Speed sprint" onExit={onExit}>
        {screen !== "ready" && <Chip icon={Timer} label={`${Math.ceil(left.current)} seconds left`} tone={low ? "text-amber-600" : "text-blue-deep"}>{clock(Math.ceil(left.current))}</Chip>}
        <Chip icon={Star} label={`${t.score} points`} tone="text-amber-500" fill>{t.score.toLocaleString("en-US")}</Chip>
      </Header>
      {screen === "play" && (
        <main className={`flex flex-1 justify-center ${phone ? "p-4" : "px-10 pb-9 pt-7"}`}>
          <div className="flex w-full max-w-[760px] flex-col gap-4">
            <ol aria-label={`Level ${level + 1} of 4, ${LEVELS[level]}`} className="grid grid-cols-4 gap-2">
              {LEVELS.map((name, lv) => (
                <li key={name} className="flex flex-col gap-1.5">
                  <span aria-hidden="true" className="flex gap-1">
                    {[0, 1, 2].map((j) => { const k = lv * 3 + j; return <span key={j} className={`h-2 flex-1 rounded ${k < t.correct ? "bg-navy" : k === t.correct ? "bg-blue" : "bg-slate-200"}`} />; })}
                  </span>
                  <span className={`text-[13px] font-bold ${lv === level ? "text-blue-deep" : "text-slate-600"}`}>{lv < level ? `✓ ${name}` : name}</span>
                </li>
              ))}
            </ol>
            <div aria-live="polite">
              {banner !== null && (
                <div className="flex items-center gap-3 rounded-2xl border border-line bg-white p-3">
                  <Ace skin="student" mood="excited" intro="hop" track={false} className="size-[52px] shrink-0" />
                  <p className="text-[15px] text-slate-700"><strong className="block font-display text-[17px] text-navy">Level {banner + 1}: {LEVELS[banner]}</strong>The questions get harder from here.</p>
                </div>
              )}
            </div>
            <div className={`flex flex-col gap-4 rounded-3xl border border-line bg-white ${phone ? "px-4 py-[18px]" : "p-7"}`}>
              <div>
                <span className="text-sm font-semibold text-slate-600">{/^(If|Solve|What|For|Which)\b/.test(q.text) ? LEVELS[level] : "Solve for x"}</span>
                <h1 className={`font-extrabold leading-tight tracking-[-0.02em] ${phone ? "text-[30px]" : "text-[42px]"} ${q.text.length > 24 ? (phone ? "!text-[22px]" : "!text-[30px]") : ""}`}>{q.text}</h1>
              </div>
              <Answers q={q} picked={picked} onPick={pick} />
              <p aria-live="polite" className="min-h-6 text-[15px] text-slate-700">{done && picked !== q.answer ? q.why : ""}</p>
            </div>
            <div className={`flex items-center gap-3 rounded-2xl border p-3 ${full ? "border-amber-500 bg-amber-50" : "border-line bg-white"}`}>
              <Flame className={`size-6 shrink-0 ${full ? "text-amber-500" : "text-slate-400"}`} fill={full ? "currentColor" : "none"} aria-hidden="true" />
              <div className="flex flex-1 flex-col gap-1.5">
                <span className="text-sm font-semibold">{full || bonus ? "Streak full: 10 seconds added" : t.streak ? `Streak ${t.streak} · ${TUNE.streakBonus - fill} more adds 10 seconds` : "Start a streak: 5 in a row adds 10 seconds"}</span>
                <span aria-hidden="true" className="flex gap-1">{[0, 1, 2, 3, 4].map((i) => <span key={i} className={`h-2 flex-1 rounded ${i < fill ? "bg-amber-500" : "bg-slate-200"}`} />)}</span>
              </div>
            </div>
          </div>
        </main>
      )}
      {screen === "ready" && (
        <main className="flex flex-1 flex-col items-center justify-center gap-4 px-5 py-8 text-center">
          <Ace skin="student" mood="focused" intro="stretch" track={false} className="size-[130px]" />
          <h1 className="text-[34px] font-extrabold tracking-[-0.02em]">Speed sprint</h1>
          <p className="max-w-[440px] text-[17px] leading-normal text-slate-600">Questions get harder every three you clear. Five in a row adds 10 seconds. See how far you get in 90 seconds.</p>
          <button type="button" onClick={start} className={BIG}><Play className="size-[18px]" fill="currentColor" aria-hidden="true" />Start sprint</button>
        </main>
      )}
      {screen === "over" && (
        <main className={`flex flex-1 justify-center ${phone ? "p-4" : "px-10 py-8"}`}>
          <div className="flex w-full max-w-[560px] flex-col gap-4">
            <div className="flex items-center gap-4">
              <Ace skin="student" mood="happy" intro="cheer" track={false} className="size-[92px] shrink-0" />
              <div>
                <h1 className="text-[30px] font-extrabold tracking-[-0.02em]">You reached {LEVELS[reached]}</h1>
                <p className="text-slate-600">{t.correct} right, {t.answered - t.correct} missed, best streak {t.bestStreak}</p>
              </div>
            </div>
            {rows.length > 0 && (
              <ul aria-label="Accuracy by level" className="flex flex-col rounded-2xl border border-line bg-white px-4">
                {rows.map(([name, d], i) => (
                  <li key={name} className={`flex items-center gap-3 py-3 ${i ? "border-t border-line" : ""}`}>
                    <span className="w-16 font-bold">{name}</span>
                    <span aria-hidden="true" className="flex flex-1 flex-wrap gap-1">
                      {d.map((ok, j) => <span key={j} className={`grid size-[22px] place-items-center rounded-md ${ok ? "bg-green-700 text-white" : "bg-red-100 text-red-700"}`}>{ok ? <Check className="size-3.5" strokeWidth={3} /> : <X className="size-3.5" strokeWidth={3} />}</span>)}
                    </span>
                    <span className="text-sm font-semibold tabular-nums text-slate-600">{d.filter(Boolean).length} of {d.length} right</span>
                  </li>
                ))}
              </ul>
            )}
            <Tiles xp={xp} items={[["Points", t.score.toLocaleString("en-US")], ["Accuracy", `${t.accuracy}%`]]} />
            {t.missed.length > 0 && (
              <ul className="flex flex-col gap-2">
                {t.missed.slice(0, 3).map((x, i) => <li key={i} className="rounded-2xl border border-line bg-white p-3 text-[15px]"><span className="font-bold">{sentence(x.text)}</span> Answer: <span className="font-bold">{x.answer}</span>. {x.why}</li>)}
              </ul>
            )}
            <div className="flex flex-wrap gap-2.5">
              <button type="button" onClick={start} className={BIG}><RotateCcw className="size-[18px]" aria-hidden="true" />Sprint again</button>
              <button type="button" onClick={onExit} className="btn btn-secondary min-h-[52px]">All games</button>
            </div>
          </div>
        </main>
      )}
    </div>
  );
}
