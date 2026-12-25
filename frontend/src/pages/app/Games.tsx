import { ArrowLeft, ArrowRight, ArrowRightLeft, BookA, Castle, Divide, Flag, Percent, Play, Quote, RotateCcw, Sailboat, Search, Split, Swords, Zap, type LucideIcon } from "lucide-react";
import { playSound } from "../../lib/sound";
import { useCallback, useEffect, useRef, useState, useMemo } from "react";
import { Link, useParams } from "react-router";
import { Ace, AceEngine, type AceMood } from "../../components/Ace";
import { AppShell, Guard } from "../../components/app/AppShell";
import { SectionTabs } from "../../components/app/SectionTabs";
import { CardSkeleton, ErrorState } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { ARCADE, ArcadeCover, ArcadeRound, COVERED } from "../../games/ArcadeRound";
import { ObbyCard } from "../../games/ObbyCard";
import { ObbyRound } from "../../games/ObbyRound";
import { GAME_DEFS, makeNext, type GameItem } from "../../content/games";
import { reportSkills } from "../../games/report";
import { SkillLog } from "../../games/skills";
import { useLoad } from "../../lib/courses";
import { fmtDate, loadSummary } from "../../lib/learning";
import { progressApi, type Game, type GamesData, type RoundResult } from "../../lib/progress";
import { orderGames } from "../../lib/progressView";
import { paths } from "../../routes";
import NotFound from "../NotFound";

const ICONS: Record<string, LucideIcon> = { quote: Quote, "arrow-right-left": ArrowRightLeft, "book-a": BookA, percent: Percent, divide: Divide, castle: Castle, flag: Flag, sailboat: Sailboat, swords: Swords, split: Split, zap: Zap, search: Search };
const TINTS = [["bg-sky", "text-blue-deep"], ["bg-navy", "text-[#93c5fd]"], ["bg-[#fffaf0]", "text-amber-700"], ["bg-green-50", "text-green-700"]];
const DIFF = ["", "bg-green-600", "bg-amber-600", "bg-red-600"];
const n = (v: number) => v.toLocaleString("en-US");

function useMidnight() {
  const [now, setNow] = useState(() => new Date());
  useEffect(() => {
    const t = setInterval(() => setNow(new Date()), 60_000);
    return () => clearInterval(t);
  }, []);
  const end = new Date(now);
  end.setHours(24, 0, 0, 0);
  const mins = Math.max(0, Math.round((end.getTime() - now.getTime()) / 60000));
  return `${Math.floor(mins / 60)}H ${mins % 60}M`;
}

export default function GamesPage() {
  return (
    <AppShell role="student">
      <div className="flex flex-col gap-[22px]">
        <SectionTabs group="practice" />
        <div className="flex items-center gap-3.5">
          <Ace skin="student" mood="excited" intro="hop" name="page" className="size-[60px] shrink-0" />
          <div>
            <h1 className="text-[34px] font-extrabold tracking-[-0.025em]">Games</h1>
            <p className="mt-1.5 text-slate">Quick rounds and arcade games that build speed on real test skills. Correct answers earn XP and count toward your daily goal.</p>
          </div>
        </div>
        <GamesBody />
      </div>
    </AppShell>
  );
}

function GamesBody() {
  const { data, error, reload } = useLoad("games", progressApi.games);
  const obby = useLoad("obby", progressApi.obby);
  const [cat, setCat] = useState("All");
  const ends = useMidnight();
  useTitle("Games");
  if (error) return <ErrorState title="Couldn't load games" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  const d: GamesData = data;
  const daily = d.games.find((g) => g.slug === d.daily)!;
  const cats = ["All", ...new Set(d.games.map((g) => g.category))];
  const games = orderGames(d, cat);
  return (
    <>
      {obby.data && <ObbyCard s={obby.data} />}
      <Link to={`/app/games/${daily.slug}?daily=1`} className="flex flex-wrap items-center gap-6 rounded-[20px] bg-blue-deep bg-[radial-gradient(rgba(255,255,255,0.14)_1.5px,transparent_1.5px)] bg-size-[22px_22px] p-6 text-white hover:text-white">
        <div className="flex flex-[1_1_320px] flex-col gap-2">
          <span className="text-xs font-bold tracking-[0.07em] text-blue-100">DAILY CHALLENGE · ENDS IN {ends}</span>
          <span className="font-display text-[30px] font-extrabold tracking-[-0.02em]">{daily.name}</span>
          <span className="text-[15px] text-blue-100">{daily.desc}{daily.best ? ` Beat ${n(daily.best)} to set a new personal best.` : ""}</span>
        </div>
        <div className="flex items-center gap-5">
          {daily.best !== null && <div className="text-center"><p className="text-xs text-blue-100">Your best</p><p className="font-display text-[28px] font-extrabold">{n(daily.best)}</p></div>}
          <span className="inline-flex min-h-[50px] items-center gap-2 rounded-xl bg-white px-[22px] font-display font-bold text-navy shadow-[0_3px_0_#1b46a8]"><Play className="size-4" fill="currentColor" aria-hidden="true" />Play</span>
        </div>
      </Link>
      <div className="flex flex-wrap gap-1.5" role="group" aria-label="Category">
        {cats.map((c) => (
          <button key={c} type="button" aria-pressed={cat === c} onClick={() => setCat(c)}
            className={`cursor-pointer rounded-full border px-3 py-[7px] text-[13px] font-semibold ${cat === c ? "border-navy bg-navy text-white" : "border-line bg-white text-slate-600"}`}>{c}</button>
        ))}
      </div>
      {d.focus && cat === "All" && (
        <p className="text-sm text-slate-600">{d.focus === "math" ? "Math" : "English"} games come first: that's where your accuracy is lower right now.</p>
      )}
      <div className="grid grid-cols-[repeat(auto-fill,minmax(min(100%,260px),1fr))] gap-3.5">
        {games.map((g) => <GameCard key={g.slug} g={g} i={d.games.indexOf(g)} />)}
      </div>
      <section className="overflow-hidden rounded-2xl border border-line bg-white">
        <h2 className="border-b border-line px-[18px] py-4 text-[17px] font-extrabold">Recent rounds</h2>
        {d.recent.length ? (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[520px] border-collapse text-sm">
              <tbody>
                {d.recent.map((r, i) => (
                  <tr key={i} className="border-b border-slate-100 last:border-0">
                    <td className="px-[18px] py-3 font-semibold">{r.game}</td>
                    <td className="px-[18px] py-3 text-slate">{fmtDate(r.date, { month: "short", day: "numeric" })}</td>
                    <td className="px-[18px] py-3 tabular-nums">{n(r.score)} {r.best && <span className="rounded-[5px] bg-[#fffaf0] px-1.5 py-px text-[11px] font-bold text-amber-700">Best</span>}</td>
                    <td className="px-[18px] py-3 text-slate">{r.correct} / {r.answered} correct</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : <p className="px-[18px] py-4 text-sm text-slate">Your rounds show up here.</p>}
      </section>
    </>
  );
}

function GameCard({ g, i }: { g: Game; i: number }) {
  const Icon = ICONS[g.icon] ?? Quote;
  const [bg, ink] = TINTS[i % TINTS.length];
  return (
    <Link to={`/app/games/${g.slug}`} className="flex flex-col overflow-hidden rounded-2xl border border-line bg-white text-navy hover:border-[#93c5fd]">
      <span className={`flex h-[92px] items-center justify-between px-[18px] ${bg} ${ink}`}>
        {COVERED.has(g.slug) ? <ArcadeCover slug={g.slug} /> : <Icon className="size-[34px]" strokeWidth={1.75} aria-hidden="true" />}
        <span className="text-[11px] font-bold uppercase tracking-[0.06em]">{g.category}</span>
      </span>
      <span className="flex flex-1 flex-col gap-2 px-4 py-3.5">
        <span className="font-display text-[17px] font-bold">{g.name}</span>
        <span className="text-[13px] leading-normal text-slate">{g.desc}</span>
        <span className="mt-auto flex items-center justify-between border-t border-slate-100 pt-2 text-xs">
          <span className="text-slate-600">{g.skill_name}</span>
          <span className="flex gap-0.5" role="img" aria-label={`Difficulty ${g.difficulty} of 3`}>
            {[1, 2, 3].map((k) => <span key={k} className={`h-3 w-1.5 rounded-[2px] ${k <= g.difficulty ? DIFF[g.difficulty] : "bg-line"}`} />)}
          </span>
        </span>
        <span className="flex justify-between text-xs text-slate">
          <span>Best <strong className="text-navy">{g.best !== null ? n(g.best) : "—"}</strong></span>
          <span>{g.rounds ? `${g.rounds} round${g.rounds === 1 ? "" : "s"}` : "New"}</span>
        </span>
      </span>
    </Link>
  );
}

// ============================================================================================
// One game
// ============================================================================================

export function GamePage() {
  const { slug = "" } = useParams();
  const daily = new URLSearchParams(window.location.search).has("daily");
  return <Guard role="student">{() => (slug === "obby" ? <ObbyRound /> : ARCADE[slug] ? <ArcadeRound key={slug} slug={slug} daily={daily} /> : <GameLoader />)}</Guard>;
}

function GameLoader() {
  const { slug } = useParams();
  const { data, error, reload } = useLoad("games", progressApi.games);
  const bank = useLoad(`game-items:${slug}`, () => progressApi.gameItems(slug ?? ""));
  const game = data?.games.find((g) => g.slug === slug);
  const next = useMemo(() => (game && bank.data ? makeNext(game.slug, bank.data.items) : null), [game, bank.data]);
  useTitle(game?.name);
  if (!slug || !GAME_DEFS[slug] || (data && !game)) return <NotFound />;
  if (error || bank.error) return <div className="grid min-h-svh place-items-center bg-navy p-6"><ErrorState title="Couldn't load this game" onRetry={() => { reload(); bank.reload(); }} /></div>;
  if (!game || !next) return <div className="min-h-svh bg-navy" />;
  return <Round key={slug} game={game} next={next} daily={new URLSearchParams(window.location.search).has("daily") && data!.daily === slug} />;
}

const SECONDS = 60;
type Phase = "intro" | "play" | "results";

function Round({ game, daily, next }: { game: Game; daily: boolean; next: () => GameItem }) {
  const def = GAME_DEFS[game.slug];
  const [phase, setPhase] = useState<Phase>("intro");
  const [t, setT] = useState(SECONDS);
  const [item, setItem] = useState<GameItem>(() => next());
  const [count, setCount] = useState(0);
  const [score, setScore] = useState(0);
  const [streak, setStreak] = useState(0);
  const [bestStreak, setBestStreak] = useState(0);
  const [right, setRight] = useState(0);
  const [fb, setFb] = useState<{ ok: boolean; text: string } | null>(null);
  const [missed, setMissed] = useState<{ text: string; answer: string; why: string }[]>([]);
  const [result, setResult] = useState<RoundResult | null>(null);
  const timer = useRef<ReturnType<typeof setInterval>>(undefined);
  const stats = useRef({ score: 0, right: 0, count: 0, bestStreak: 0 });
  const log = useRef(new SkillLog());
  stats.current = { score, right, count, bestStreak };
  const mult = Math.min(4, 1 + Math.floor(streak / 3));

  const finish = useCallback(async () => {
    clearInterval(timer.current);
    setPhase("results");
    const s = stats.current;
    reportSkills(game.slug, log.current.results);
    try {
      const r = await progressApi.round(game.slug, { score: s.score, correct: s.right, answered: s.count, best_streak: s.bestStreak, daily });
      setResult(r);
      if (r.is_best || r.first) playSound("win");
      void loadSummary(true);
    } catch {
      setResult(null);
    }
  }, [game.slug, daily]);

  const start = () => {
    clearInterval(timer.current);
    setPhase("play");
    setT(SECONDS);
    setItem(next());
    log.current = new SkillLog();
    setCount(0); setScore(0); setStreak(0); setBestStreak(0); setRight(0); setFb(null); setMissed([]); setResult(null);
    timer.current = setInterval(() => setT((x) => x - 1), 1000);
  };
  useEffect(() => () => clearInterval(timer.current), []);
  useEffect(() => {
    if (phase === "play" && t <= 0) void finish();
  }, [t, phase, finish]);

  const answer = useCallback((i: number) => {
    if (phase !== "play") return;
    const ok = i === item.answer;
    log.current.add(item.skill, ok, item.options.length);
    const s = ok ? streak + 1 : 0;
    const m = Math.min(4, 1 + Math.floor(s / 3));
    setCount((c) => c + 1);
    setStreak(s);
    setBestStreak((b) => Math.max(b, s));
    if (ok) {
      setRight((r) => r + 1);
      setScore((x) => x + 100 * m);
    } else {
      setMissed((list) => [...list, { text: item.text, answer: item.options[item.answer], why: item.why }]);
    }
    setFb({ ok, text: ok ? `+${100 * m}` : item.why });
    playSound(ok ? "correct" : "wrong");
    AceEngine.emit(ok ? (s > 0 && s % 3 === 0 ? "celebrate" : "perk") : "incorrect", { target: "game" });
    setItem(next());
  }, [phase, item, streak, def]);

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (phase !== "play") return;
      if (def.binary && e.key === "ArrowLeft") answer(0);
      else if (def.binary && e.key === "ArrowRight") answer(1);
      else if (/^[1-4]$/.test(e.key) && Number(e.key) <= item.options.length) answer(Number(e.key) - 1);
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [phase, answer, def.binary, item.options.length]);

  const mood: AceMood = streak >= 6 ? "excited" : t <= 10 ? "focused" : "idle";
  const best = result?.best ?? game.best ?? 0;
  const newBest = !!result && (result.is_best || (result.first && score > 0));
  return (
    <div className="flex min-h-svh flex-col bg-navy bg-[radial-gradient(rgba(147,197,253,0.12)_1.5px,transparent_1.5px)] bg-size-[26px_26px] text-white">
      <header className="flex h-16 items-center gap-3.5 px-[18px]">
        <Link to={paths.games} aria-label="Back to games" className="grid size-[38px] place-items-center rounded-[10px] border border-white/18 text-slate-300 hover:text-white"><ArrowLeft className="size-[18px]" aria-hidden="true" /></Link>
        {phase === "play" && <Ace skin="student" mood={mood} name="game" track={false} className="size-11 shrink-0" />}
        <span className="min-w-0 flex-1 truncate font-display text-lg font-bold">{game.name}{daily ? <span className="ml-2 text-xs font-semibold text-[#93c5fd]">Daily challenge</span> : null}</span>
        {phase === "play" && (
          <span className="flex items-center gap-[18px] tabular-nums">
            <Stat label="SCORE" value={n(score)} />
            <Stat label="STREAK" value={`×${mult}`} tone="text-amber-400" />
            <Stat label="TIME" value={`0:${String(Math.max(0, t)).padStart(2, "0")}`} tone={t <= 10 ? "text-red-400" : ""} />
          </span>
        )}
      </header>
      {phase === "play" && <div className="h-1 bg-white/12"><div className="h-full bg-blue transition-[width] duration-1000 ease-linear" style={{ width: `${(Math.max(0, t) / SECONDS) * 100}%` }} /></div>}
      <main id="main" className="flex flex-1 items-center justify-center px-5 pb-12 pt-8">
        {phase === "intro" && (
          <div className="flex w-full max-w-[560px] flex-col items-center gap-5 text-center">
            <Ace skin="student" mood="excited" intro="wave" className="size-[110px] shrink-0" />
            <h1 className="text-[40px] font-extrabold tracking-[-0.02em]">How to play</h1>
            <ol className="flex w-full flex-col gap-2.5 text-left">
              {def.rules.map((r, i) => <li key={i} className="flex gap-3.5 rounded-[14px] bg-white/7 p-3.5"><span className="font-display font-extrabold text-[#93c5fd]">{i + 1}</span>{r}</li>)}
            </ol>
            <button type="button" onClick={start} className="btn btn-primary min-h-[54px] rounded-[14px] px-8 text-lg font-bold shadow-[0_4px_0_#1b46a8]">Start round</button>
            <span className="text-[13px] text-slate-400">{def.skillLine}{game.best ? ` · Your best: ${n(game.best)}` : ""}</span>
          </div>
        )}
        {phase === "play" && (
          <div className="flex w-full max-w-[720px] flex-col items-center gap-6">
            <span className="text-[13px] font-semibold text-[#93c5fd]">{def.binary ? "Sentence" : "Question"} {count + 1}</span>
            <div className={`flex min-h-[180px] w-full items-center justify-center whitespace-pre-line rounded-[20px] border-4 bg-white p-8 text-center font-display text-[clamp(22px,2.8vw,30px)] font-semibold leading-[1.4] text-navy ${fb === null ? "border-white" : fb.ok ? "border-green-600" : "border-red-500"}`} aria-live="polite">
              {item.text}
            </div>
            <div className={`min-h-6 text-center font-bold ${fb?.ok ? "text-green-400" : "text-red-300"}`} aria-live="polite">{fb?.text}</div>
            {def.binary ? (
              <div className="grid w-full grid-cols-2 gap-3.5">
                <button type="button" onClick={() => answer(0)} className="flex min-h-[72px] cursor-pointer items-center justify-center gap-2.5 rounded-2xl bg-green-600 font-display text-xl font-bold shadow-[0_4px_0_#15803d] active:translate-y-px">
                  <ArrowLeft className="size-[18px]" aria-hidden="true" />{item.options[0]}
                </button>
                <button type="button" onClick={() => answer(1)} className="flex min-h-[72px] cursor-pointer items-center justify-center gap-2.5 rounded-2xl bg-red-500 font-display text-xl font-bold shadow-[0_4px_0_#b91c1c] active:translate-y-px">
                  {item.options[1]}<ArrowRight className="size-[18px]" aria-hidden="true" />
                </button>
              </div>
            ) : (
              <div className={`grid w-full gap-3 ${item.options.length > 3 ? "grid-cols-2" : "grid-cols-1 sm:grid-cols-3"}`}>
                {item.options.map((o, i) => (
                  <button key={o + i} type="button" onClick={() => answer(i)} className="flex min-h-16 cursor-pointer items-center justify-center gap-2.5 rounded-2xl bg-white/10 px-3 font-display text-lg font-bold ring-1 ring-white/20 hover:bg-white/16 active:translate-y-px">
                    <span className="text-sm text-[#93c5fd]">{i + 1}</span>{o}
                  </button>
                ))}
              </div>
            )}
          </div>
        )}
        {phase === "results" && (
          <div className="flex w-full max-w-[560px] flex-col items-center gap-[18px] text-center">
            <Ace skin="student" mood={newBest ? "proud" : "happy"} intro={newBest ? "celebrate" : "nod"} className="size-[100px] shrink-0" />
            <span className={`text-[13px] font-bold tracking-[0.07em] ${newBest ? "text-amber-400" : "text-[#93c5fd]"}`}>{newBest ? "NEW PERSONAL BEST" : best ? `BEST: ${n(best)}` : "ROUND OVER"}</span>
            <h1 className="text-[64px] font-extrabold leading-none tracking-[-0.03em] tabular-nums">{n(score)}</h1>
            <div className="flex w-full gap-2.5">
              {[["Accuracy", count ? `${Math.round((100 * right) / count)}%` : "—"], ["Answered", String(count)], ["Best streak", String(bestStreak)]].map(([l, v]) => (
                <div key={l} className="flex-1 rounded-[14px] bg-white/7 p-3.5"><p className="text-xs text-[#93c5fd]">{l}</p><p className="mt-1 font-display text-2xl font-extrabold">{v}</p></div>
              ))}
            </div>
            {result && result.xp > 0 && <p className="text-sm text-slate-300">+{result.xp} XP</p>}
            {missed.length > 0 && (
              <details className="w-full rounded-[14px] bg-white/7 p-3.5 text-left text-sm">
                <summary className="cursor-pointer font-semibold">Review what you missed ({missed.length})</summary>
                <ul className="mt-3 flex flex-col gap-3">
                  {missed.slice(0, 12).map((m, i) => (
                    <li key={i} className="border-t border-white/10 pt-3"><span className="block whitespace-pre-line text-white">{m.text}</span><span className="text-green-400">Answer: {m.answer}.</span> <span className="text-slate-300">{m.why}</span></li>
                  ))}
                </ul>
              </details>
            )}
            <div className="flex flex-wrap justify-center gap-2.5">
              <button type="button" onClick={start} className="btn btn-primary min-h-[50px] px-6"><RotateCcw className="size-4" aria-hidden="true" />Play again</button>
              <Link to={paths.games} className="btn min-h-[50px] border border-white/25 px-5 text-white hover:bg-white/10">All games</Link>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

function Stat({ label, value, tone = "" }: { label: string; value: string; tone?: string }) {
  return (
    <span className="flex flex-col items-end">
      <span className="text-[11px] font-semibold text-[#93c5fd]">{label}</span>
      <span className={`font-display text-[22px] font-extrabold ${tone}`}>{value}</span>
    </span>
  );
}
