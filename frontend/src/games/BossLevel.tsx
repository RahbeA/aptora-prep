import { ArrowRight, Crown, Heart, HeartCrack, Swords } from "lucide-react";
import { useRef, useState } from "react";
import { Ace } from "../components/Ace";
import { BOSS_FINAL, BOSS_QUESTIONS } from "./content";
import { Answers, BIG, Header, ROOT, Tally, Tiles, useNarrow } from "./lib";
import { Sprite, type BossPose } from "./sprites";
import type { GameProps, Question } from "./types";

export const TUNE = { hearts: 3, hits: 6 };

/** No timer. Three hearts, six hits, and the last hit is one harder question. */
/** With `unit`, it's a unit review: the questions come from that unit's skills (bossUnits.ts). */
export function BossLevel({ questions = BOSS_QUESTIONS, final = BOSS_FINAL, unit, end, onFinish, onExit, xp }: GameProps & { questions?: Question[]; final?: Question; unit?: string; end?: { won: string; lost: string } }) {
  const [root, phone] = useNarrow();
  const [hearts, setHearts] = useState(TUNE.hearts);
  const [hits, setHits] = useState(TUNE.hits);
  const [n, setN] = useState(0);
  const [picked, setPicked] = useState<number | null>(null);
  const [over, setOver] = useState<"won" | "lost" | null>(null);
  // Which question is up is decided when it appears, so the screen doesn't change under the answer.
  const [last, setLast] = useState(false);
  const tally = useRef(new Tally());
  const q = last ? final : questions[n % questions.length];
  const done = picked !== null;
  const right = done && picked === q.answer;
  const quiet = last && !done;
  // Unit reviews for reading and English carry a sentence or a short excerpt, so long questions get a smaller heading.

  const pick = (i: number) => {
    const ok = i === q.answer;
    tally.current.add(q, ok);
    setPicked(i);
    if (!ok) return setHearts((h) => h - 1);
    setHits((h) => h - 1);
    if (hits === 1) { setOver("won"); tally.current.finish(true, onFinish); }
  };
  const next = () => {
    if (hearts <= 0) { setOver("lost"); tally.current.finish(false, onFinish); return; }
    setPicked(null);
    setLast(hits === 1);
    if (!last) setN((x) => x + 1);
  };
  const again = () => { tally.current = new Tally(); setHearts(TUNE.hearts); setHits(TUNE.hits); setN(0); setPicked(null); setLast(false); setOver(null); };

  const pose: BossPose = right ? "hurt" : done ? "gloat" : last ? "final" : "idle";
  return (
    <div ref={root} className={`${ROOT} ${quiet && !over ? "!bg-[#0b1429]" : ""}`}>
      <Header title={unit ? `Boss level · ${unit} review` : "Boss level"} onExit={onExit}>
        <span role="img" aria-label={`${hearts} hearts left`} className="flex items-center gap-1">
          {Array.from({ length: TUNE.hearts }, (_, i) => (i < hearts ? <Heart key={i} className="size-6 text-red-600" fill="currentColor" aria-hidden="true" /> : <HeartCrack key={i} className="size-6 text-slate-400" aria-hidden="true" />))}
        </span>
        <span className="text-sm font-bold">{hearts} left</span>
      </Header>
      {!over ? (
        <main className={`flex flex-1 ${phone ? "flex-col" : "flex-row"}`}>
          <section className={`flex items-center justify-center bg-[#1d1746] text-white ${phone ? "gap-4 p-4" : "w-[42%] shrink-0 flex-col gap-[18px] p-8"} ${quiet ? "bg-[radial-gradient(circle_at_50%_45%,rgba(167,139,250,0.34),rgba(29,23,70,0)_58%)]" : "bg-[radial-gradient(rgba(196,181,253,0.16)_1.5px,transparent_1.5px)] bg-size-[22px_22px]"}`}>
            <Sprite name="sign-snatcher" pose={pose} label="The Sign Snatcher, a purple block creature clutching minus signs" className={`shrink-0 ${phone ? "w-28" : "w-[260px]"}`} />
            <div className={`flex min-w-0 flex-col gap-2 ${phone ? "items-start" : "w-full items-center text-center"}`}>
              <span className={`font-display font-extrabold leading-tight ${phone ? "text-xl" : "text-[28px]"}`}>The Sign Snatcher</span>
              <span className="text-sm text-violet-200">{last ? "“One sign left. You’ll never find it.”" : done && !right ? "“I’ll take that minus, thanks.”" : "“Every sign you drop is mine.”"}</span>
              <div className="flex w-full max-w-[300px] flex-col gap-[5px]">
                <div aria-hidden="true" className="flex gap-1">{Array.from({ length: TUNE.hits }, (_, i) => <span key={i} className={`h-3.5 flex-1 rounded ${i < hits ? "bg-streak" : "bg-white/20"}`} />)}</div>
                <span className="text-sm font-bold">{hits === 1 ? "1 hit to go" : `${hits} hits to go`}</span>
              </div>
            </div>
          </section>
          <section className={`flex flex-1 justify-center ${phone ? "items-start px-4 pb-7 pt-5" : "items-center px-12 py-8"} ${quiet ? "bg-[#0b1429] text-white" : ""}`}>
            <div className="flex w-full max-w-[560px] flex-col gap-[18px]">
              <span className={`inline-flex items-center gap-[7px] text-sm font-bold ${quiet ? "text-amber-300" : "text-blue-700"}`}>{last ? <Crown className="size-[17px]" aria-hidden="true" /> : <Swords className="size-[17px]" aria-hidden="true" />}{last ? "Final question" : `Question ${tally.current.answered + (done ? 0 : 1)}`}</span>
              <h1 className={`text-balance font-extrabold leading-tight ${q.text.length > 120 ? (phone ? "text-xl" : "text-2xl") : last ? (phone ? "text-2xl" : "text-[32px]") : phone ? "text-[30px]" : "text-[40px]"}`}>{q.text}</h1>
              {quiet && <p className="text-slate-300">No timer on this one. Take a breath and work it out.</p>}
              <Answers q={q} picked={picked} onPick={pick} />
              <div aria-live="polite">{done && <p className={`rounded-[14px] px-4 py-3 leading-relaxed text-slate-700 ${right ? "bg-green-50" : "bg-red-50"}`}><strong className={right ? "text-green-700" : "text-red-700"}>{right ? "Direct hit." : "You lose a heart."}</strong> {q.why}</p>}</div>
              {done && <button type="button" onClick={next} className={`${BIG} self-start`}>{hearts <= 0 ? "See how you did" : "Next question"}<ArrowRight className="size-[18px]" aria-hidden="true" /></button>}
            </div>
          </section>
        </main>
      ) : (
        <main className="flex flex-1 items-center justify-center px-5 py-8">
          <div className="flex w-full max-w-[560px] flex-col items-center gap-4 text-center">
            <div className="flex items-end justify-center gap-5"><Ace skin="student" mood={over === "won" ? "proud" : "encouraging"} intro={over === "won" ? "celebrate" : "wave"} className="size-[132px]" /><Sprite name="sign-snatcher" pose={over === "won" ? "beaten" : "gloat"} className="w-[132px]" /></div>
            <h1 className="text-[34px] font-extrabold tracking-[-0.02em]">{over === "won" ? "You beat the Sign Snatcher" : "The Sign Snatcher got away"}</h1>
            <p className="text-[17px] leading-relaxed text-slate-600">{over === "won" ? (end?.won ?? "Every minus sign is back where it belongs.") : `You landed ${TUNE.hits - hits} of ${TUNE.hits} hits. ${end?.lost ?? "Signs are where the points went, so start there and come back."}`}</p>
            <Tiles xp={xp} items={[["Hearts left", `${hearts} of ${TUNE.hearts}`], ["Right", `${tally.current.correct} of ${tally.current.answered}`]]} />
            <div className="flex flex-wrap justify-center gap-2.5"><button type="button" onClick={again} className={BIG}>{over === "won" ? "Fight again" : "Try again"}</button><button type="button" onClick={onExit} className="btn btn-secondary min-h-[52px]">All games</button></div>
          </div>
        </main>
      )}
    </div>
  );
}
