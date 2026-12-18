import { ArrowRight, CircleCheck, Flame, RotateCcw, Star, TriangleAlert } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Ace } from "../components/Ace";
import { BIG, Chip, Header, ROOT, Tally, Tiles, useNarrow } from "./lib";
import { QUICK_TRAPS, sentence, shuffle, TRAP_HUNT, type Hunt, type TrapCode } from "./quick";
import { TRAP_ICONS } from "./trapIcons";
import type { GameProps, Question } from "./types";

export const TUNE = { cards: 8 };

/** A Hunt as a Question, so Tally can keep score and list what got away. */
const asQuestion = (h: Hunt): Question => ({ text: h.text, options: [h.answer], answer: 0, why: h.why, skill: h.skill, choices: QUICK_TRAPS.length });

/** Eight pieces of wrong work. Name the trap in each. The bad line lights up after you pick. */
export function TrapHunter({ cards = TRAP_HUNT, onFinish, onExit, xp }: GameProps & { cards?: Hunt[] }) {
  const [root, phone] = useNarrow();
  const [deck, setDeck] = useState(() => shuffle(cards).slice(0, TUNE.cards));
  const [n, setN] = useState(0);
  const [pick, setPick] = useState<TrapCode | null>(null);
  const [results, setResults] = useState<boolean[]>([]);
  const [over, setOver] = useState(false);
  const tally = useRef(new Tally());
  const head = useRef<HTMLHeadingElement>(null);
  const nextBtn = useRef<HTMLButtonElement>(null);
  const moved = useRef(false);
  const t = tally.current;
  const h = deck[n];
  const picked = pick !== null;
  // Keyboard focus follows the hunt: the Next button after a pick, the heading for the next card.
  useEffect(() => {
    if (!moved.current) { moved.current = true; return; }
    (picked ? nextBtn.current : head.current)?.focus();
  }, [picked, n]);
  const done = pick !== null;
  const ok = pick === h.trap;

  const choose = (code: TrapCode) => {
    if (done) return;
    const right = code === h.trap;
    setPick(code);
    setResults((r) => [...r, right]);
    t.add(asQuestion(h), right);
  };
  const next = () => {
    if (n + 1 >= deck.length) { setOver(true); t.finish(t.correct > deck.length / 2, onFinish); return; }
    setN(n + 1); setPick(null);
  };
  const again = () => { tally.current = new Tally(); setDeck(shuffle(cards).slice(0, TUNE.cards)); setN(0); setPick(null); setResults([]); setOver(false); };

  const header = (
    <Header title="Trap hunter" onExit={onExit}>
      <Chip icon={Flame} label={`Streak ${t.streak}`} tone="text-orange-700">{t.streak}</Chip>
      <Chip icon={Star} label={`${t.score} points`} tone="text-amber-500" fill>{t.score.toLocaleString("en-US")}</Chip>
    </Header>
  );

  if (over) {
    const byTrap = QUICK_TRAPS.map((tp) => {
      const seen = deck.map((d, i) => [d.trap, results[i]] as const).filter(([c]) => c === tp.code);
      return { ...tp, caught: seen.filter(([, r]) => r).length, of: seen.length };
    }).filter((x) => x.of);
    const away = deck.filter((_, i) => !results[i]);
    return (
      <div ref={root} className={ROOT}>
        {header}
        <main className={`flex flex-1 justify-center ${phone ? "p-4" : "px-10 py-8"}`}>
          <div className="flex w-full max-w-[560px] flex-col gap-4">
            <div className="flex items-center gap-4">
              <Ace skin="student" mood="proud" intro="celebrate" track={false} className="size-[92px] shrink-0" />
              <h1 className="text-[30px] font-extrabold tracking-[-0.02em]">{t.correct} of {deck.length} traps caught</h1>
            </div>
            <ul aria-label="Traps caught by type" className="flex flex-col rounded-2xl border border-line bg-white px-4">
              {byTrap.map((x, i) => {
                const all = x.caught === x.of;
                return (
                  <li key={x.code} className={`flex items-center gap-3 py-3 ${i ? "border-t border-line" : ""}`}>
                    {all ? <CircleCheck className="size-5 shrink-0 text-green-700" aria-hidden="true" /> : <TriangleAlert className="size-5 shrink-0 text-amber-800" aria-hidden="true" />}
                    <span className="flex-1 font-semibold">{x.name}</span>
                    <span className={`text-sm font-bold tabular-nums ${all ? "text-green-700" : "text-amber-800"}`}>{x.caught} of {x.of} caught</span>
                  </li>
                );
              })}
            </ul>
            <Tiles xp={xp} items={[["Points", t.score.toLocaleString("en-US")], ["Best streak", String(t.bestStreak)]]} />
            {away.length > 0 && (
              <div className="flex flex-col gap-2">
                <h2 className="text-lg font-bold">{away.length === 1 ? "The one that got away" : "The ones that got away"}</h2>
                {away.slice(0, 3).map((d, i) => <p key={i} className="rounded-2xl border border-line bg-white p-3 text-[15px]"><span className="font-bold">{sentence(d.text)}</span> Trap: {QUICK_TRAPS.find((x) => x.code === d.trap)?.name.toLowerCase()}. {d.why}</p>)}
              </div>
            )}
            <div className="flex flex-wrap gap-2.5">
              <button type="button" onClick={again} className={BIG}><RotateCcw className="size-[18px]" aria-hidden="true" />Hunt again</button>
              <button type="button" onClick={onExit} className="btn btn-secondary min-h-[52px]">All games</button>
            </div>
          </div>
        </main>
      </div>
    );
  }

  return (
    <div ref={root} className={ROOT}>
      {header}
      <main className={`flex flex-1 justify-center ${phone ? "p-4" : "px-10 pb-9 pt-7"}`}>
        <div className="flex w-full max-w-[900px] flex-col gap-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h1 ref={head} tabIndex={-1} className={`font-extrabold tracking-[-0.02em] outline-none ${phone ? "text-[24px]" : "text-[28px]"}`}>Which trap caused this?</h1>
            <div className="flex items-center gap-2.5 text-sm font-semibold text-slate-600">
              Trap {n + 1} of {deck.length}
              <span aria-hidden="true" className="flex gap-1">
                {deck.map((_, i) => <span key={i} className={`size-2.5 rounded-full ${i < results.length ? (results[i] ? "bg-green-700" : "bg-red-600") : i === n ? "bg-blue" : "bg-slate-300"}`} />)}
              </span>
            </div>
          </div>
          <section aria-label="A student’s work" className={`flex items-center gap-4 rounded-3xl bg-navy text-white ${phone ? "p-4" : "px-[30px] py-6"}`}>
            <div className="flex min-w-0 flex-1 flex-col gap-1.5 font-display">
              <span className="font-sans text-xs font-bold uppercase tracking-wider text-[#93c5fd]">A student wrote</span>
              {h.work.map((l, i) => (
                <span key={i} className={`-mx-2 flex flex-wrap items-baseline gap-x-3 rounded-lg px-2 py-0.5 font-bold ${phone ? "text-[21px]" : "text-[26px]"} ${done && l.fix ? "bg-amber-300/[0.16]" : ""}`}>
                  {l.text}
                  {done && l.fix && <span className="font-sans text-sm font-semibold text-amber-300"><span className="sr-only">This line is the mistake. </span>{l.fix}</span>}
                </span>
              ))}
            </div>
            {!phone && <Ace skin="student" mood={!done ? "curious" : ok ? "excited" : "encouraging"} intro={!done ? "think" : ok ? "correct" : "nod"} track={false} className="size-[130px] shrink-0" />}
          </section>
          <div className={`grid gap-2.5 ${phone ? "grid-cols-1" : "grid-cols-4"}`}>
            {QUICK_TRAPS.map((tp) => {
              const Icon = TRAP_ICONS[tp.icon];
              const real = done && tp.code === h.trap;
              const mine = done && tp.code === pick && !real;
              return (
                <button key={tp.code} type="button" disabled={done} aria-pressed={tp.code === pick} onClick={() => choose(tp.code)}
                  className={`flex gap-3 rounded-2xl border-2 p-3.5 text-left ${phone ? "min-h-20 flex-row items-center" : "min-h-[180px] flex-col items-start"} ${done ? "" : "cursor-pointer hover:border-blue"} ${real ? "border-green-600 bg-green-50" : mine ? "border-red-500 bg-red-50" : "border-slate-300 bg-white"}`}>
                  <span className={`grid size-11 shrink-0 place-items-center rounded-xl ${real ? "bg-green-700 text-white" : mine ? "bg-red-600 text-white" : "bg-[#fff7ea] text-amber-800"}`}><Icon className="size-6" aria-hidden="true" /></span>
                  <span className="flex flex-col gap-0.5">
                    <span className="font-bold text-navy">{tp.name}</span>
                    <span className="text-sm text-slate-600">{tp.desc}</span>
                    {real && <span className="text-[13px] font-bold text-green-700">{ok ? "✓ Caught" : "✓ This was the trap"}</span>}
                    {mine && <span className="text-[13px] font-bold text-red-700">✕ Your pick</span>}
                  </span>
                </button>
              );
            })}
          </div>
          <div aria-live="polite">
            {done && (
              <div className={`flex flex-wrap items-center gap-3 rounded-2xl border p-4 ${ok ? "border-green-600 bg-green-50" : "border-red-300 bg-red-50"}`}>
                <p className="min-w-0 flex-1 text-[15px] leading-normal text-slate-700"><strong className={ok ? "text-green-700" : "text-red-700"}>{ok ? "Caught it." : "It got away."}</strong> {h.why}</p>
                <button ref={nextBtn} type="button" onClick={next} className={BIG}>{n + 1 >= deck.length ? "See results" : "Next"}<ArrowRight className="size-[18px]" aria-hidden="true" /></button>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
