import { ArrowRight, Check, RotateCcw, Star, TriangleAlert, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Ace } from "../components/Ace";
import { BIG, Chip, Header, ROOT, Tally, Tiles, useNarrow } from "./lib";
import { BEAT_ACE, QUICK_TRAPS, shuffle, trapName, type AceRound, type TrapCode } from "./quick";
import { TRAP_ICONS } from "./trapIcons";
import type { GameProps } from "./types";

export const TUNE = { rounds: 5 };

type Step = 1 | 2 | 3;

/** Ace shows confident wrong work. Pick the right answer, then name his trap. Both right wins the round. No timer. */
export function BeatAce({ rounds = BEAT_ACE, onFinish, onExit, xp }: GameProps & { rounds?: AceRound[] }) {
  const [root, phone] = useNarrow();
  const [deck, setDeck] = useState(() => shuffle(rounds).slice(0, TUNE.rounds));
  const [n, setN] = useState(0);
  const [step, setStep] = useState<Step>(1);
  const [answer, setAnswer] = useState<number | null>(null);
  const [trap, setTrap] = useState<TrapCode | null>(null);
  const [over, setOver] = useState(false);
  const tally = useRef(new Tally());
  const head = useRef<HTMLHeadingElement>(null);
  const nextBtn = useRef<HTMLButtonElement>(null);
  const moved = useRef(false);
  const t = tally.current;
  const r = deck[n];
  // Keyboard focus follows the round: the heading for a new step, the Next button once the round is decided.
  useEffect(() => {
    if (!moved.current) { moved.current = true; return; }
    (step === 3 ? nextBtn.current : head.current)?.focus();
  }, [step, n]);
  const done = step === 3;
  const win = done && answer === r.answer && trap === r.trap;
  const aceWins = t.answered - t.correct;

  const pickAnswer = (i: number) => { if (step !== 1 || i === r.ace) return; setAnswer(i); setStep(2); };
  const pickTrap = (code: TrapCode) => {
    if (step !== 2) return;
    setTrap(code);
    setStep(3);
    // The round needs both, but the skill is solving the equation: a right answer with the wrong trap name still counts.
    t.add(r, answer === r.answer && code === r.trap, answer === r.answer);
  };
  const next = () => {
    if (n + 1 >= deck.length) { setOver(true); t.finish(t.correct > deck.length / 2, onFinish); return; }
    setN(n + 1); setStep(1); setAnswer(null); setTrap(null);
  };
  const again = () => { tally.current = new Tally(); setDeck(shuffle(rounds).slice(0, TUNE.rounds)); setN(0); setStep(1); setAnswer(null); setTrap(null); setOver(false); };

  const says = step === 1 ? `Ace got ${r.options[r.ace]}, and he looks pretty sure about it.`
    : step === 2 ? "Ace isn’t so sure anymore. Show him where he slipped."
      : win ? "Ace sees it now." : answer === r.answer ? "Right answer. The trap was a different one." : "This trap got both of you. Look at the fix.";

  if (over) {
    return (
      <div ref={root} className={ROOT}>
        <Header title="Beat Ace" onExit={onExit}><Chip icon={Star} label={`${t.score} points`} tone="text-amber-500" fill>{t.score.toLocaleString("en-US")}</Chip></Header>
        <main className="flex flex-1 flex-col items-center justify-center gap-4 px-5 py-8 text-center">
          <Ace skin="student" mood={t.correct > aceWins ? "surprised" : "encouraging"} intro={t.correct > aceWins ? "shake" : "wave"} track={false} className="size-[110px]" />
          <h1 className="text-[32px] font-extrabold tracking-[-0.02em]">{t.correct > aceWins ? "You beat Ace" : t.correct === aceWins ? "You and Ace tied" : "Ace took this one"}</h1>
          <p className="text-[17px] text-slate-600">You {t.correct}, Ace {aceWins}. {t.correct > aceWins ? "You caught his traps." : "Every round you lost has its fix written out. Try again with fresh rounds."}</p>
          <div className="w-full max-w-[480px]"><Tiles xp={xp} items={[["Rounds won", `${t.correct} of ${t.answered}`], ["Points", t.score.toLocaleString("en-US")]]} /></div>
          <div className="flex flex-wrap justify-center gap-2.5">
            <button type="button" onClick={again} className={BIG}><RotateCcw className="size-[18px]" aria-hidden="true" />Play again</button>
            <button type="button" onClick={onExit} className="btn btn-secondary min-h-[52px]">All games</button>
          </div>
        </main>
      </div>
    );
  }

  return (
    <div ref={root} className={ROOT}>
      <Header title="Beat Ace" onExit={onExit}><Chip icon={Star} label={`${t.score} points`} tone="text-amber-500" fill>{t.score.toLocaleString("en-US")}</Chip></Header>
      <main className={`flex flex-1 justify-center ${phone ? "px-4 pb-6 pt-3.5" : "px-10 py-8"}`}>
        <div className={`flex w-full max-w-[1000px] gap-4 ${phone ? "flex-col" : "flex-row items-start"}`}>
          <section aria-label="Ace’s work" className={`flex flex-col gap-3 rounded-3xl bg-navy text-white ${phone ? "p-4" : "w-[400px] shrink-0 px-[26px] pb-[26px] pt-[22px]"}`}>
            <div className="flex justify-between text-sm font-semibold text-[#93c5fd]"><span>Round {n + 1} of {deck.length}</span><span>You {t.correct} · Ace {aceWins}</span></div>
            <div className={`flex items-center gap-3 ${phone ? "flex-row" : "flex-col items-start"}`}>
              <Ace skin="student" mood={!done ? "proud" : win ? "surprised" : "encouraging"} intro={!done ? "nod" : win ? "shake" : "wave"} track={false} className={phone ? "size-[92px] shrink-0" : "size-[170px]"} />
              <p aria-live="polite" className="text-[15px] leading-normal text-blue-100">{says}</p>
            </div>
            <div className="flex flex-col gap-1.5 rounded-2xl bg-white/[0.07] p-4 font-display">
              <span className="font-sans text-xs font-bold uppercase tracking-wider text-[#93c5fd]">Ace’s work</span>
              {r.work.map((l, i) => (
                <span key={i} className={`flex flex-wrap items-baseline gap-x-3 ${phone ? "text-[18px]" : "text-[21px]"} font-bold`}>
                  <span className={done && l.fix ? "text-slate-400 line-through" : ""}>{l.text}</span>
                  {done && l.fix && <span className="text-amber-300"><span className="sr-only">should be </span>{l.fix}</span>}
                </span>
              ))}
            </div>
          </section>
          <section className={`flex min-w-0 flex-1 flex-col gap-3.5 rounded-3xl border border-line bg-white ${phone ? "p-4" : "px-[26px] pb-[26px] pt-[22px]"}`}>
            <ol className="flex flex-wrap gap-2">
              {(["Pick the answer", "Name the trap"] as const).map((label, i) => {
                const k = i + 1; const past = step > k; const on = step === k;
                return (
                  <li key={label} aria-current={on ? "step" : undefined} className={`inline-flex items-center gap-2 text-sm font-bold ${on ? "text-blue-deep" : "text-slate-600"}`}>
                    <span className={`grid size-6 place-items-center rounded-full text-xs ${past ? "bg-navy text-white" : on ? "bg-blue text-white" : "bg-slate-200 text-slate-600"}`}>{past ? <Check className="size-3.5" strokeWidth={3} aria-hidden="true" /> : k}</span>{label}
                  </li>
                );
              })}
            </ol>
            <h1 ref={head} tabIndex={-1} className={`font-extrabold tracking-[-0.02em] outline-none ${phone ? "text-[24px]" : "text-[28px]"}`}>
              {step === 1 ? `Ace is wrong. ${r.text.startsWith("If") ? r.text : "What is x really?"}` : step === 2 ? "Which trap did Ace fall for?" : win ? "You beat Ace" : "Ace takes this round"}
            </h1>
            {step === 1 && (
              <div className="grid grid-cols-2 gap-2.5">
                {r.options.map((o, i) => {
                  const his = i === r.ace;
                  return (
                    <button key={i} type="button" disabled={his} onClick={() => pickAnswer(i)}
                      className={`flex min-h-16 flex-wrap items-center gap-x-3 gap-y-1 rounded-[14px] border-2 px-3.5 py-2.5 text-left text-[19px] font-semibold ${his ? "border-slate-200 bg-slate-100 text-slate-500" : "cursor-pointer border-slate-300 bg-white text-navy hover:border-blue"}`}>
                      <span className="grid size-[30px] shrink-0 place-items-center rounded-full border-[1.5px] border-slate-300 text-[13px] font-bold text-slate-600">{"ABCD"[i]}</span>
                      {o}{his && <span className="text-[13px] text-slate-600">Ace’s answer</span>}
                    </button>
                  );
                })}
              </div>
            )}
            {step >= 2 && (
              <div className={`grid gap-2.5 ${phone ? "grid-cols-1" : "grid-cols-2"}`}>
                {QUICK_TRAPS.map((tp) => {
                  const Icon = TRAP_ICONS[tp.icon];
                  const real = done && tp.code === r.trap;
                  const mine = done && tp.code === trap && !real;
                  return (
                    <button key={tp.code} type="button" disabled={done} onClick={() => pickTrap(tp.code)}
                      className={`flex min-h-16 items-center gap-3 rounded-[14px] border-2 px-3.5 py-2.5 text-left ${done ? "" : "cursor-pointer hover:border-blue"} ${real ? "border-green-600 bg-green-50" : mine ? "border-red-500 bg-red-50" : "border-slate-300 bg-white"}`}>
                      <span className={`grid size-10 shrink-0 place-items-center rounded-xl ${real ? "bg-green-700 text-white" : mine ? "bg-red-600 text-white" : "bg-[#fff7ea] text-amber-800"}`}><Icon className="size-5" aria-hidden="true" /></span>
                      <span className="flex flex-col">
                        <span className="font-semibold text-navy">{tp.name}</span>
                        {real && <span className="text-[13px] font-bold text-green-700">{trap === r.trap ? "✓ You named it" : "✓ This was the trap"}</span>}
                        {mine && <span className="text-[13px] font-bold text-red-700">✕ Your pick</span>}
                      </span>
                    </button>
                  );
                })}
              </div>
            )}
            {done && (
              <div aria-live="polite" className="flex flex-col gap-3 border-t border-line pt-3.5">
                <p className="text-[15px] leading-normal text-slate-700">
                  {answer === r.answer ? <><Check className="mr-1 inline size-4 text-green-700" aria-hidden="true" />{r.options[r.answer]} is right. </> : <><X className="mr-1 inline size-4 text-red-700" aria-hidden="true" />The answer is {r.options[r.answer]}. </>}
                  {r.why}
                </p>
                <span className="inline-flex items-center gap-1.5 self-start rounded-full bg-amber-50 px-3 py-1.5 text-sm font-bold text-amber-800"><TriangleAlert className="size-[15px]" aria-hidden="true" />Trap: {trapName(r.trap)}</span>
                <div className="flex flex-wrap items-center gap-3">
                  <button ref={nextBtn} type="button" onClick={next} className={BIG}>{n + 1 >= deck.length ? "See results" : "Next round"}<ArrowRight className="size-[18px]" aria-hidden="true" /></button>
                  <span className="font-display font-bold text-slate-600">{win ? "You win this round" : "Ace wins this round"}</span>
                </div>
              </div>
            )}
          </section>
        </div>
      </main>
    </div>
  );
}
