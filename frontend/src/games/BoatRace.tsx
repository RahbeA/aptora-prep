import { meters } from "../lib/progressView";
import { ChevronsDown, ChevronsUp, Equal, Flag, Flame, RotateCcw, Timer, TrendingDown, TrendingUp } from "lucide-react";
import { useRef, useState } from "react";
import { Ace } from "../components/Ace";
import { BOAT_QUESTIONS } from "./content";
import { Answers, BIG, Chip, clamp, clock, Header, ROOT, Tally, Tiles, useFrame, useLater, useNarrow, useRepaint } from "./lib";
import { Sprite } from "./sprites";
import type { GameProps, Question } from "./types";

/** Distance is 0 to 100. Speed is a step from 1 to 5. */
export const TUNE = { seconds: 90, startSpeed: 2, maxSpeed: 5, perStep: 0.56, surge: 6, riley: 1.56 };
const SPEED = ["Drifting", "Slow", "Steady", "Quick", "Fast", "Full speed"];
const ME = "#1d4ed8";
const RILEY = "#c2410c";

/** Right answers speed the boat up, misses slow it down. It never goes backward. */
export function BoatRace({ questions = BOAT_QUESTIONS, onFinish, onExit, xp }: GameProps & { questions?: Question[] }) {
  const [root, phone] = useNarrow();
  const [screen, setScreen] = useState<"ready" | "race" | "over">("ready");
  const [picked, setPicked] = useState<number | null>(null);
  const [n, setN] = useState(0);
  const race = useRef({ me: 0, riley: 0, speed: TUNE.startSpeed, left: TUNE.seconds });
  const tally = useRef(new Tally());
  const paint = useRepaint();
  const later = useLater();
  const r = race.current;
  const q = questions[n % questions.length];

  useFrame(screen === "race", (dt) => {
    r.me = Math.min(100, r.me + r.speed * TUNE.perStep * dt);
    r.riley = Math.min(100, r.riley + TUNE.riley * dt);
    r.left = Math.max(0, r.left - dt);
    if (r.me >= 100 || r.riley >= 100 || r.left <= 0) { setScreen("over"); tally.current.finish(r.me >= r.riley, onFinish); }
    paint();
  });

  const start = () => { race.current = { me: 0, riley: 0, speed: TUNE.startSpeed, left: TUNE.seconds }; tally.current = new Tally(); setPicked(null); setN(0); setScreen("race"); };
  const pick = (i: number) => {
    const ok = i === q.answer;
    tally.current.add(q, ok);
    r.speed = clamp(r.speed + (ok ? 1 : -1), 1, TUNE.maxSpeed);
    if (ok) r.me = Math.min(100, r.me + TUNE.surge);
    setPicked(i);
    later(ok ? 700 : 1600, () => { setPicked(null); setN((x) => x + 1); });
  };

  const done = picked !== null && screen === "race";
  const good = done && picked === q.answer;
  const gap = Math.round(r.me - r.riley);
  const won = r.me >= r.riley;
  const left = (p: number) => `calc(${phone ? 8 : 24}px + (100% - ${phone ? 112 : 204}px) * ${(p / 100).toFixed(4)})`;
  const [Icon, tone, text] = good ? [ChevronsUp, "text-green-700", "Right. Your boat surges ahead."] as const : done ? [ChevronsDown, "text-red-700", "Not this time. You drop one speed step."] as const
    : gap > 0 ? [TrendingUp, "text-slate-700", `You’re ${meters(gap)} ahead`] as const : gap < 0 ? [TrendingDown, "text-slate-700", `You’re ${meters(-gap)} behind. Two in a row will close it.`] as const : [Equal, "text-slate-700", "Neck and neck"] as const;

  return (
    <div ref={root} className={ROOT}>
      <Header title="Boat race" onExit={onExit}>
        <Chip icon={Timer} label={`${Math.ceil(r.left)} seconds left`} tone="text-blue-deep">{clock(Math.ceil(r.left))}</Chip>
        <Chip icon={Flame} label={`Streak ${tally.current.streak}`} tone="text-orange-700">{tally.current.streak}</Chip>
      </Header>
      <section aria-label={`You are ${Math.round(r.me)} percent of the way. Riley is ${Math.round(r.riley)} percent.`} className={`relative shrink-0 overflow-hidden bg-blue-200 ${phone ? "h-60" : "h-80"}`}>
        <svg aria-hidden="true" viewBox="0 0 1280 300" preserveAspectRatio="xMidYMid slice" className="absolute inset-0 size-full">
          <rect width="1280" height="64" fill="#e6f1ff" /><path d="M0 64C90 20 170 44 250 64C350 14 450 34 540 64C660 26 760 40 860 64C980 10 1090 36 1280 64Z" fill="#a9cbf5" /><rect y="62" width="1280" height="240" fill="#7fb2f7" /><path d="M0 180H1280" stroke="#dbeafe" strokeWidth="3" strokeDasharray="18 16" />
          <path d={[[60, 100], [300, 126], [560, 96], [820, 132], [1080, 104], [150, 212], [420, 252], [680, 222], [930, 262], [1150, 226], [30, 276]].map(([x, y]) => `M${x} ${y}q12 -9 24 0q12 9 24 0`).join("")} stroke="#a9ccfb" strokeWidth="4" fill="none" strokeLinecap="round" />
        </svg>
        <div aria-hidden="true" className="absolute bottom-0 top-[21%] w-4 bg-[repeating-conic-gradient(#101c38_0_25%,#fff_0_50%)] bg-size-[16px_16px]" style={{ right: phone ? 34 : 70 }} />
        <Sprite name="buoy" className="absolute top-[16%] w-11" style={{ right: phone ? 20 : 56 }} />
        {[{ me: true, at: r.me, top: phone ? 46 : 54, color: ME }, { me: false, at: r.riley, top: phone ? 140 : 186, color: RILEY }].map((b) => (
          <div key={b.color} className="absolute" style={{ top: b.top, left: left(b.at), width: phone ? 86 : 130 }}>
            {b.me ? <Sprite name="boat" pose={good ? "surge" : done ? "slow" : "sail"} c={b.color} box="0 0 130 98" className="w-full overflow-visible" /> : <Sprite name="boat-riley" pose={screen === "race" && r.riley > 72 && gap < 6 ? "surge" : "sail"} c={b.color} box="0 0 130 98" className="w-full overflow-visible" />}
            {b.me && <Ace skin="student" track={false} interactive={false} mood={good ? "excited" : done ? "surprised" : screen === "over" ? (won ? "proud" : "encouraging") : "focused"} className={`!absolute bottom-[38%] left-[14%] ${phone ? "size-10" : "size-[60px]"}`} />}
            <span className="absolute left-0 top-full whitespace-nowrap rounded-lg px-[9px] py-[3px] text-[13px] font-bold text-white" style={{ background: b.color }}>{b.me ? (good && !phone ? "You · surge!" : "You") : phone ? "Riley" : "Riley (practice racer)"}</span>
          </div>
        ))}
      </section>
      <div className="grid grid-cols-2 gap-px border-b border-line bg-line">
        {[["You", r.speed, ME], ["Riley (practice racer)", 3, RILEY]].map(([who, v, c]) => (
          <div key={who as string} className="flex flex-wrap items-center gap-x-3 gap-y-1 bg-white px-3.5 py-2.5 text-sm sm:px-6">
            <span className="font-bold" style={{ color: c as string }}>{who}</span>
            <span aria-hidden="true" className="flex gap-[3px]">{[1, 2, 3, 4, 5].map((i) => <span key={i} className="h-3 w-4 rounded-[3px]" style={{ background: i <= (v as number) ? (c as string) : "#dbe3ee" }} />)}</span>
            <span className="font-semibold text-slate-600">{SPEED[v as number]}</span>
          </div>
        ))}
      </div>
      <main className="flex flex-1 justify-center p-4 sm:px-10 sm:pb-8 sm:pt-6">
        {screen === "race" && (
          <div className="flex w-full max-w-[760px] flex-col gap-3.5">
            <div className={`flex min-h-7 items-center gap-2 text-[15px] font-bold ${tone}`}><Icon className="size-[18px]" aria-hidden="true" />{text}</div>
            <h1 className={`font-extrabold leading-tight ${phone ? "text-[26px]" : "text-[34px]"}`}>{q.text}</h1>
            <Answers q={q} picked={picked} onPick={pick} />
            <p aria-live="polite" className="min-h-6 text-[15px] text-slate-700">{done && !good ? q.why : ""}</p>
          </div>
        )}
        {screen === "ready" && (
          <div className="flex w-full max-w-[560px] flex-col items-center gap-3.5 self-center text-center">
            <Sprite name="face-riley" className="size-[84px]" />
            <h1 className="text-[30px] font-extrabold tracking-[-0.02em]">Race Riley to the buoy</h1>
            <p className="text-[17px] leading-relaxed text-slate-600">Right answers speed your boat up. Misses slow it down. Riley is a practice racer we built, set to about your pace.</p>
            <button type="button" onClick={start} className={BIG}><Flag className="size-[18px]" aria-hidden="true" />Start race</button>
          </div>
        )}
        {screen === "over" && (
          <div className="flex w-full max-w-[560px] flex-col items-center gap-4 self-center text-center">
            <Sprite name="face-riley" pose={won ? "lose" : "win"} className="size-[84px]" />
            <h1 className="text-[32px] font-extrabold tracking-[-0.02em]">{gap === 0 ? "A dead heat" : won ? `You won by ${gap} meters` : `Riley won by ${-gap} meters`}</h1>
            <p className="text-[17px] text-slate-600">{won ? "Your speed held to the end." : "You were in it. A couple more right answers would have done it."}</p>
            <Tiles xp={xp} items={[["Accuracy", `${tally.current.accuracy}%`], ["Right", `${tally.current.correct} of ${tally.current.answered}`]]} />
            <div className="flex flex-wrap justify-center gap-2.5"><button type="button" onClick={start} className={BIG}><RotateCcw className="size-[18px]" aria-hidden="true" />Rematch</button><button type="button" onClick={onExit} className="btn btn-secondary min-h-[52px]">All games</button></div>
          </div>
        )}
      </main>
    </div>
  );
}
