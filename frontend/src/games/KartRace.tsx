import { ArrowRight, ArrowUp, ArrowUpLeft, ArrowUpRight, Check, ChevronsDown, ChevronsUp, Crosshair, Crown, Flag, Flame, Rocket, RotateCcw, Route, Shield, ShieldCheck, TrendingUp, X, Zap } from "lucide-react";
import { useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import { Ace } from "../components/Ace";
import { KART_QUESTIONS, KART_SHORTCUTS, RACERS } from "./content";
import { meters } from "../lib/progressView";
import { camera, newKartGame, nextGate, place, resolve, slipping, spendBoost, step, TUNE, type KartState, type Lane } from "./kartEngine";
import { BIG, Chip, clamp, f1, Header, Pill, ROOT, Tally, Tiles, useFrame, reducedMotion, useLater, useNarrow, useRepaint } from "./lib";
import { Cockpit, FinishArch, KartDex, KartNova, KartRiley, Pennant, Pine, Sprite, Tires, Tree, type KartPose } from "./sprites";
import type { GameProps, Question } from "./types";

const KARTS = [KartRiley, KartNova, KartDex];
const LANES = ["left", "middle", "right"];
const LANE_ICONS = [ArrowUpLeft, ArrowUp, ArrowUpRight];
const ORD = ["1st", "2nd", "3rd", "4th"];
const ME = "#1d4ed8";

/** Every answer is a lane. Right gates boost, wrong gates are mud, and the race waits while the student reads. */
export function KartRace({ questions = KART_QUESTIONS, shortcuts = KART_SHORTCUTS, onFinish, onExit, xp }: GameProps & { questions?: Question[]; shortcuts?: Question[] }) {
  const [root, phone] = useNarrow();
  const game = useRef<KartState>(newKartGame());
  const tally = useRef(new Tally());
  const [screen, setScreen] = useState<"ready" | "race" | "over">("ready");
  const paint = useRepaint();
  const later = useLater();
  const g = game.current;
  const q = g.shortcut ? shortcuts[g.hard % shortcuts.length] : questions[g.gate % questions.length];

  useFrame(screen === "race", (dt) => {
    const now = game.current;
    const drove = step(now, dt);
    if (drove !== null) {
      const ok = drove === q.answer;
      tally.current.add(q, ok);
      resolve(now, ok);
      if (ok) later(1500, () => { nextGate(now); paint(); });
    }
    if (now.over) { setScreen("over"); tally.current.finish(place(now) === 1, onFinish); }
    paint();
  });

  const start = () => { game.current = newKartGame(); tally.current = new Tally(); later(0, () => {}); setScreen("race"); };
  const steer = (lane: number) => { if (g.phase === "ask") { g.pick = clamp(lane, 0, 2) as Lane; paint(); } };
  const keys = (e: KeyboardEvent) => {
    const d = e.key === "ArrowLeft" ? -1 : e.key === "ArrowRight" ? 1 : 0;
    if (d) { e.preventDefault(); steer((g.pick ?? 1) + d); }
  };
  const racing = screen === "race";
  const rank = place(g);
  const order = [...RACERS.map((r, i) => ({ ...r, me: false as const, at: g.rivals[i] })), { name: "You", letter: "Y", color: ME, me: true as const, at: g.at, face: null }].sort((a, b) => b.at - a.at);
  const ahead = order[rank - 2];
  const behind = order[rank];
  const sprint = g.gate >= TUNE.gates;
  const news: [typeof Flag, string, string] = screen === "ready" ? [Flag, "Engines on", "text-slate-700"] : screen === "over" ? [Flag, "Race over", "text-slate-700"]
    : g.phase === "mud" ? [ChevronsDown, "You hit the mud. Paused while you read.", "text-red-700"] : g.phase === "shield" ? [ShieldCheck, "Your shield took the hit", "text-green-700"]
    : ahead ? [g.boost > 0 ? ChevronsUp : Crosshair, `${ahead.name} is ${meters(ahead.at - g.at)} ahead`, g.boost > 0 ? "text-green-700" : "text-slate-700"]
    : [Crown, `You lead by ${meters(g.at - behind.at)}`, "text-slate-700"];
  const NewsIcon = news[0];

  return (
    <div ref={root} className={ROOT}>
      <Header title="Kart race" onExit={onExit}>
        <Chip icon={Flame} label={`Streak ${g.streak}`} tone="text-orange-700">{g.streak}</Chip>
        <Chip icon={Zap} label={`${tally.current.score} points`} tone="text-blue-deep">{tally.current.score}</Chip>
      </Header>
      <section className="relative shrink-0 overflow-clip bg-[#bfe0ff]">
        <Road g={g} phone={phone} q={q} racing={racing} over={screen === "over"} />
        <div className="absolute aspect-square" style={phone ? { left: "23%", bottom: "5%", width: "13%" } : { left: "29.4%", bottom: "10%", width: "10%" }}>
          <Ace skin="student" track={false} interactive={false} className="size-full" mood={screen === "over" ? (rank === 1 ? "proud" : "encouraging") : !racing ? "excited" : g.phase === "mud" ? "surprised" : g.boost > 0 ? "excited" : g.phase === "shield" ? "proud" : "focused"} />
        </div>
        {/* The place badge and the map stay in view when a short screen (1366x768) scrolls the scene up to show the answers. */}
        <div className="pointer-events-none absolute inset-0"><div className="sticky top-0 h-0">
        <div className={`absolute flex items-center gap-3 rounded-2xl bg-navy text-white ${phone ? "left-2.5 top-2.5 px-3 py-2" : "left-[18px] top-[18px] px-[18px] py-3"}`}>
          <span className={`font-display font-extrabold leading-none ${phone ? "text-[26px]" : "text-[40px]"}`}>{ORD[rank - 1]}</span>
          <span className="flex flex-col text-sm leading-snug"><span className="font-bold">of 4</span><span className="text-slate-300">Lap {Math.min(TUNE.laps, 1 + Math.floor(g.at / (TUNE.length / TUNE.laps)))} of {TUNE.laps}</span></span>
        </div>
        <TrackMap phone={phone} order={order} />
        </div></div>
      </section>
      <div className="flex flex-wrap items-center gap-x-[18px] gap-y-2 border-y border-line bg-white px-4 py-2.5 sm:px-6">
        <span className={`flex flex-[1_1_200px] items-center gap-2 text-[15px] font-bold ${news[2]}`}><NewsIcon className="size-[18px]" aria-hidden="true" />{news[1]}</span>
        <div className="flex gap-2">
          <button type="button" disabled={!g.boosts || !racing} onClick={() => { spendBoost(g); paint(); }} aria-label={g.boosts ? `Use a boost. You have ${g.boosts}` : "No boost yet. Three in a row earns one"}
            className={`flex min-h-11 items-center gap-[7px] rounded-xl border-[1.5px] px-3.5 text-sm font-bold ${g.boosts ? "cursor-pointer border-blue-deep bg-blue-deep text-white" : "border-slate-300 bg-canvas text-slate"}`}><Rocket className="size-[17px]" aria-hidden="true" />Boost{g.boosts ? ` × ${g.boosts}` : ""}</button>
          <span role="img" aria-label={g.shield ? "Shield ready" : "No shield yet. Five in a row earns one"} className={`flex min-h-11 items-center gap-[7px] rounded-xl border-[1.5px] px-3.5 text-sm font-bold ${g.shield ? "border-sky-600 bg-sky-100 text-sky-800" : "border-slate-300 bg-canvas text-slate"}`}><Shield className="size-[17px]" aria-hidden="true" />{g.shield ? "Shield on" : "Shield"}</span>
        </div>
      </div>
      <main className="flex flex-1 justify-center p-4 sm:px-10 sm:pb-8 sm:pt-6">
        {screen === "ready" && (
          <div className="flex w-full max-w-[720px] flex-col items-center gap-4 self-center text-center">
            <h1 className="text-[30px] font-extrabold tracking-[-0.02em]">Two laps, ten gates</h1>
            <p className="text-[17px] leading-relaxed text-slate-600">Each gate is an answer. Steer through the right one for a boost. Three in a row earns an extra boost, and five earns a shield.</p>
            <div className="flex flex-wrap justify-center gap-2">
              <Racer><Ace skin="student" mood="happy" track={false} interactive={false} className="size-[38px]" />You</Racer>
              {RACERS.map((r) => <Racer key={r.name}><Sprite name={r.face} className="size-[38px]" />{r.name}</Racer>)}
            </div>
            <p className="text-sm text-slate-600">Riley, Nova and Dex are practice racers we built, not other students. They keep close to your pace.</p>
            <button type="button" onClick={start} className={BIG}><Flag className="size-[18px]" aria-hidden="true" />Start race</button>
          </div>
        )}
        {racing && g.phase === "ask" && !sprint && (
          <div onKeyDown={keys} className="flex w-full max-w-[860px] flex-col gap-3.5">
            <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1"><span className="text-[15px] font-bold text-blue-700">{g.shortcut ? "Shortcut gate" : `Gate ${g.gate + 1} of ${TUNE.gates}`}</span><span className="text-sm text-slate-600">{g.pick === null ? "Pick a lane" : `Heading for the ${LANES[g.pick]} gate. You can still switch.`}</span></div>
            <h1 className={`font-extrabold leading-tight ${phone ? "text-[28px]" : "text-4xl"}`}>{q.text}</h1>
            <div className="grid grid-cols-3 gap-2.5">
              {q.options.map((o, i) => {
                const on = g.pick === i;
                const Icon = LANE_ICONS[i];
                return (
                  <button key={i} type="button" aria-pressed={on} onClick={() => steer(i)} className={`flex min-h-[88px] cursor-pointer flex-col items-center justify-center gap-0.5 rounded-[18px] border-[3px] ${on ? "border-blue-deep bg-sky shadow-[0_4px_0_#93b8fb]" : "border-slate-300 bg-white shadow-[0_4px_0_#cbd5e1]"}`}>
                    <span className={`flex items-center gap-[5px] text-[13px] font-bold capitalize ${on ? "text-blue-700" : "text-slate-600"}`}><Icon className="size-[15px]" aria-hidden="true" />{on ? "Your lane" : LANES[i]}</span>
                    <span className={`font-display font-extrabold leading-tight ${phone ? "text-[27px]" : "text-[34px]"}`}>{o}</span>
                  </button>
                );
              })}
            </div>
            {!phone && <p className="text-sm text-slate-600">On a keyboard, use the left and right arrows to change lanes.</p>}
          </div>
        )}
        {racing && g.phase === "ask" && sprint && <div className="w-full max-w-[860px]"><h1 className="text-[28px] font-extrabold">Last stretch</h1><p className="mt-1.5 text-slate-600">No more gates. Use any boosts you saved.</p></div>}
        {racing && g.phase === "good" && (
          <div aria-live="polite" className="flex w-full max-w-[860px] flex-col gap-2">
            <Pill icon={Check} tone="good">Right gate</Pill>
            <h1 className="text-[28px] font-extrabold">{g.wasShortcut ? "Shortcut cleared" : g.streak % TUNE.streakForShield === 0 ? "Five in a row. You earned a shield" : g.streak % TUNE.streakForBoost === 0 ? "Three in a row. You earned a boost" : "Boost pad"}</h1>
            <p className="text-slate-700">{q.why}</p>
          </div>
        )}
        {racing && (g.phase === "mud" || g.phase === "shield") && (
          <div aria-live="polite" className="flex w-full max-w-[860px] flex-col gap-3">
            {g.phase === "mud" ? <Pill icon={X} tone="bad">Wrong gate</Pill> : <Pill icon={ShieldCheck} tone="sky">Shield used</Pill>}
            <h1 className="text-[26px] font-extrabold">The right gate was {q.options[q.answer]}</h1>
            <p className="leading-relaxed text-slate-700">{q.why}</p>
            <button type="button" onClick={() => { nextGate(g); paint(); }} className={`${BIG} self-start`}>Keep racing<ArrowRight className="size-[18px]" aria-hidden="true" /></button>
          </div>
        )}
        {racing && g.phase === "fork" && (
          <div className="flex w-full max-w-[860px] flex-col gap-3.5">
            <h1 className="text-[28px] font-extrabold">Shortcut ahead. Take it?</h1>
            <div className="grid gap-2.5 sm:grid-cols-2">
              <Fork icon={<Route className="size-[22px]" aria-hidden="true" />} tone="bg-slate-600" box="border-slate-300 bg-white" title="Stay on the main road" text="A regular question, a regular boost" onClick={() => { g.phase = "ask"; paint(); }} />
              <Fork icon={<TrendingUp className="size-[22px]" aria-hidden="true" />} tone="bg-amber-700" box="border-amber-400 bg-amber-50" title="Take the shortcut" text="A hard question. Get it and you skip ahead" onClick={() => { g.shortcut = true; g.phase = "ask"; paint(); }} />
            </div>
          </div>
        )}
        {screen === "over" && (
          <div className="flex w-full max-w-[860px] flex-col items-center gap-6 sm:flex-row">
            <div className="flex w-full flex-1 flex-col gap-3.5">
              <h1 className="text-[32px] font-extrabold tracking-[-0.02em]">{rank === 1 ? "You took first" : `You finished ${ORD[rank - 1]}`}</h1>
              <p className="text-slate-600">You hit {tally.current.correct} of {tally.current.answered} gates{rank === 1 ? " and held the lead to the line." : ". A couple more right and this is a different race."}</p>
              <Tiles xp={xp} items={[["Accuracy", `${tally.current.accuracy}%`], ["Best streak", String(tally.current.bestStreak)]]} />
              <div className="flex flex-wrap gap-2.5"><button type="button" onClick={start} className={BIG}><RotateCcw className="size-[18px]" aria-hidden="true" />Race again</button><button type="button" onClick={onExit} className="btn btn-secondary min-h-[52px]">All games</button></div>
            </div>
            <ol className="w-full rounded-2xl border border-line bg-white px-4 py-1.5 sm:max-w-[340px]">
              {order.map((r, i) => (
                <li key={r.name} className={`flex min-h-[50px] items-center gap-3 ${i ? "border-t border-line" : ""} ${r.me ? "font-bold" : ""}`}>
                  <span className="w-5 font-display text-lg font-extrabold">{i + 1}</span>
                  {r.me ? <Ace skin="student" mood="happy" track={false} interactive={false} className="size-[38px]" /> : <Sprite name={r.face} pose={i === 0 ? "win" : i === 3 ? "lose" : "calm"} className="size-[38px]" />}
                  <span className="flex-1 text-[15px]">{r.me ? "You" : `${r.name} (practice racer)`}</span>
                  <span className="text-sm text-slate-600">{i ? `−${Math.max(1, Math.round(order[0].at - r.at))} m` : "Winner"}</span>
                </li>
              ))}
            </ol>
          </div>
        )}
      </main>
    </div>
  );
}

const Racer = ({ children }: { children: ReactNode }) => <span className="inline-flex min-h-12 items-center gap-2 rounded-full border border-slate-300 bg-white pl-2 pr-4 text-[15px] font-semibold">{children}</span>;

function Fork({ icon, tone, box, title, text, onClick }: { icon: ReactNode; tone: string; box: string; title: string; text: string; onClick: () => void }) {
  return (
    <button type="button" onClick={onClick} className={`flex min-h-[76px] cursor-pointer items-center gap-3.5 rounded-[18px] border-2 px-4 py-3 text-left ${box}`}>
      <span className={`grid size-11 shrink-0 place-items-center rounded-[14px] text-white ${tone}`}>{icon}</span>
      <span className="flex flex-col"><span className="font-display text-lg font-bold">{title}</span><span className="text-[15px] leading-snug text-slate-600">{text}</span></span>
    </button>
  );
}

function TrackMap({ phone, order }: { phone: boolean; order: { name: string; letter: string; color: string; me: boolean; at: number }[] }) {
  const spot = (t: number) => { const a = (t % 1) * Math.PI * 2 - Math.PI / 2; return [80 + 62 * Math.cos(a) + 5 * Math.sin(2 * a), 52 + 36 * Math.sin(a) + 3.6 * Math.sin(3 * a)]; };
  const track = `M${Array.from({ length: 60 }, (_, i) => spot(i / 60).map(f1).join(" ")).join("L")}Z`;
  return (
    <div className={`absolute rounded-2xl border-[1.5px] border-slate-300 bg-white/95 p-1.5 ${phone ? "right-2.5 top-2.5 w-[104px]" : "right-[18px] top-[18px] w-[172px]"}`}>
      <svg viewBox="0 0 160 104" role="img" aria-label={`Track map. Order: ${order.map((o) => o.name).join(", ")}`} className="block w-full">
        <path d={track} fill="none" stroke="#475569" strokeWidth="15" strokeLinejoin="round" /><path d={track} fill="none" stroke="#e2e8f0" strokeWidth="2" strokeDasharray="5 5" /><path d="M76 8V25" stroke="#101c38" strokeWidth="5" />
        {[...order].sort((a, b) => Number(a.me) - Number(b.me)).map((d) => { const [x, y] = spot(Math.max(0, d.at) / (TUNE.length / TUNE.laps)); return <g key={d.name}><circle cx={x} cy={y} r={d.me ? 10 : 8.5} fill={d.color} stroke="#fff" strokeWidth="2.5" /><text x={x} y={y + 4} textAnchor="middle" fontSize="11" fontWeight="800" fill="#fff">{d.letter}</text></g>; })}
      </svg>
    </div>
  );
}

/** The view from the seat. Everything is drawn far to near, so nothing needs a z-index. */
function Road({ g, phone, q, racing, over }: { g: KartState; phone: boolean; q: Question; racing: boolean; over: boolean }) {
  const { W, H, horizon, bend, X, Y, pt, quad, size } = camera(g, phone);
  const still = reducedMotion();
  const k = phone ? 0.5 : 1;

  let grass = "", white = "", red = "", dashes = "";
  for (let i = Math.floor((g.at - 4) / 6), end = i + 30; i < end; i++) {
    const z1 = Math.max(-4.5, i * 6 - g.at);
    const z2 = (i + 1) * 6 - g.at;
    if (z2 <= -4.5) continue;
    const curb = quad(z1, z2, -1.09, -0.98) + quad(z1, z2, 0.98, 1.09);
    if (i % 2) { grass += `M0 ${f1(Y(z1))}H${W}V${f1(Y(z2))}H0Z`; white += curb; } else { red += curb; dashes += quad(z1, z2, -0.345, -0.322) + quad(z1, z2, 0.322, 0.345); }
  }
  const zs = [-4.5, -2, 0, 3, 6, 10, 16, 24, 36, 54, 80, 120, 190];
  const road = `M${zs.map((z) => pt(z, -1)).join("L")}L${[...zs].reverse().map((z) => pt(z, 1)).join("L")}Z`;

  const things: { z: number; key: string; node: ReactNode }[] = [];
  const add = (key: string, z: number, o: number, scale: number, node: ReactNode) => {
    if (z > 1 && z < 150) things.push({ z, key, node: <g key={key} transform={`translate(${pt(z, o)}) scale(${(size(z) * scale).toFixed(4)})`} opacity={z > 110 ? (150 - z) / 40 : 1}>{node}</g> });
  };
  for (let i = Math.floor(g.at / 9), end = i + 17; i < end; i++) {
    const h = (i * 7919) % 13;
    const side = i % 2 ? 1 : -1;
    add(`a${i}`, i * 9 - g.at, side * (1.28 + (h % 4) * 0.3), 2, g.shortcut ? <Pine /> : h < 5 ? <Tree /> : h < 9 ? <Pine /> : h < 11 ? <Pennant c={["#fbbf24", "#3478f6", "#f472b6"][h % 3]} /> : <Tires />);
    if (h % 2) add(`b${i}`, i * 9 + 4 - g.at, -side * (1.9 + (h % 3) * 0.4), 2.1, h % 3 ? <Tree /> : <Pine />);
  }
  const asking = racing && (g.phase === "ask" || g.phase === "fork") && g.gate < TUNE.gates;
  const gateZ = Math.max(1.2, TUNE.gateAt(g.gate) - g.at);
  if (asking) add("gate", gateZ, 0, 1, <Gate g={g} q={q} />);
  const lineZ = TUNE.length - g.at;
  if (lineZ < 150) add("finish", Math.max(1.2, lineZ), 0, 1, <FinishArch />);
  let boxesA = "", boxesB = "";
  if (lineZ < 120 && lineZ > -4) for (let a = 0; a < 2; a++) for (let b = 0; b < 12; b++) { const s = quad(lineZ + a * 2.4, lineZ + a * 2.4 + 2.4, -1 + b / 6, -1 + (b + 1) / 6); if ((a + b) % 2) boxesA += s; else boxesB += s; }

  const tags: ReactNode[] = [];
  g.rivals.forEach((r, i) => {
    const z = r - g.at;
    const o = TUNE.rivals[i].lane * 0.66;
    if (z <= 1.5 || z >= 130) return;
    const Kart = KARTS[i];
    const pose: KartPose = racing && slipping(i, r) ? "mud" : racing && z < 12 ? "boost" : "drive";
    add(`r${i}`, z, o, 1.15, <Kart pose={pose} />);
    if (z > 60 || (phone && (over || (asking && gateZ < 60))) || (asking && z > gateZ - 1)) return;
    const { name, color } = RACERS[i];
    const w = name.length * 9 + 18;
    const x = X(z, o);
    const y = Y(z) - 218 * size(z) - 34;
    tags.push(<g key={name}><rect x={x - w / 2} y={y} width={w} height="26" rx="8" fill={color} /><text x={x} y={y + 18} textAnchor="middle" fontSize="15" fontWeight="700" fill="#fff">{name}</text></g>);
  });
  things.sort((a, b) => b.z - a.z);

  const hills = (n: number, d: (i: number) => string) => Array.from({ length: n }, (_, i) => d(i)).join("");
  const chevron = (z: number) => { const o = ((g.pick ?? 1) - 1) * 0.66; return `M${pt(z, o - 0.2)}L${pt(z + 2.6, o)}L${pt(z, o + 0.2)}L${pt(z + 0.9, o + 0.2)}L${pt(z + 3.6, o)}L${pt(z + 0.9, o - 0.2)}Z`; };
  const turn = racing && g.pick !== null ? (g.pick - 1 - g.lane) * 40 : 0;
  const dash = phone ? 0.4 : 1;
  return (
    <svg role="img" aria-label={`Road ahead from the driver’s seat. You are ${ORD[place(g) - 1]} of 4.`} viewBox={`0 0 ${W} ${H}`} className="block h-auto w-full">
      <rect width={W} height={H} fill="#bfe0ff" /><circle cx={W * 0.8 - bend * 0.06} cy={H * 0.15} r={phone ? 18 : 34} fill="#fde68a" />
      <g fill="#fff">{[[0.12, 0.12], [0.42, 0.07], [0.66, 0.16], [0.97, 0.1]].map(([x, y], i) => <path key={i} transform={`translate(${f1(x * W - bend * 0.12)} ${f1(y * H)}) scale(${k})`} d="M0 0a20 20 0 0 1 38 -12a27 27 0 0 1 50 6a17 17 0 0 1 2 26h-88a14 14 0 0 1 -2 -20z" />)}</g>
      <path fill="#a8c8ec" d={`M${f1(-W * 0.3 - bend * 0.15)} ${horizon}${hills(9, (i) => { const h = H * (0.1 + ((i * 37) % 5) * 0.025); return `l${W * 0.1} ${-h}l${W * 0.1} ${h}`; })}Z`} />
      <path fill="#7fbf94" d={`M${f1(-W * 0.4 - bend * 0.25)} ${horizon + 1}${hills(10, (i) => `q${W * 0.1} ${-H * (0.1 + (i % 3) * 0.04)} ${W * 0.2} 0`)}Z`} />
      <rect y={horizon} width={W} height={H - horizon} fill="#6cbb7d" /><path d={grass} fill="#7cc98c" /><path d={white} fill="#f8fafc" /><path d={red} fill="#dc2626" />
      <path d={road} fill={g.shortcut || (g.phase === "good" && g.wasShortcut) ? "#b98d5a" : "#5b6678"} /><path d={dashes} fill="#f8fafc" /><path d={boxesA} fill="#fff" /><path d={boxesB} fill="#101c38" />
      {racing && g.phase === "good" && <path d={[2, 5, 9].map(chevron).join("")} fill="#fcd34d" />}
      {things.map((t) => t.node)}
      {tags}
      {racing && g.boost > 0 && !still && <path stroke="#fff" strokeWidth={phone ? 4 : 7} strokeLinecap="round" opacity="0.75" d={Array.from({ length: 14 }, (_, i) => { const a = (i / 14) * Math.PI * 2 + 0.2; const r1 = W * (0.3 + (i % 3) * 0.05); const r2 = r1 + W * 0.14; return `M${f1(W / 2 + Math.cos(a) * r1)} ${f1(horizon + 20 + Math.sin(a) * r1 * 0.62)}L${f1(W / 2 + Math.cos(a) * r2)} ${f1(horizon + 20 + Math.sin(a) * r2 * 0.62)}`; }).join("")} />}
      {racing && g.phase === "mud" && <g fill="#7a5230" opacity="0.88">{[[0.14, 0.3, 0.05], [0.22, 0.52, 0.035], [0.84, 0.36, 0.045], [0.74, 0.2, 0.024], [0.3, 0.2, 0.02], [0.9, 0.62, 0.03], [0.1, 0.66, 0.026], [0.62, 0.5, 0.018]].map(([x, y, r], i) => <ellipse key={i} cx={x * W} cy={y * H} rx={r * W} ry={r * W * 0.8} />)}</g>}
      {racing && (g.shield || g.phase === "shield") && <path d={`M${W * 0.12} ${H}C${W * 0.1} ${H * 0.3} ${W * 0.9} ${H * 0.3} ${W * 0.88} ${H}`} fill="#38bdf8" fillOpacity="0.16" stroke="#0284c7" strokeWidth={phone ? 4 : 7} />}
      <g transform={`translate(${W / 2} ${H - 112 * dash}) scale(${dash})`}><Cockpit turn={Number(f1(turn))} /></g>
    </svg>
  );
}

function Gate({ g, q }: { g: KartState; q: Question }) {
  const fork = g.phase === "fork";
  const signs = fork ? [{ c: -310, text: "Main", on: false, hard: false }, { c: 310, text: "Shortcut", on: false, hard: true }] : q.options.map((text, i) => ({ c: (i - 1) * 400, text, on: g.pick === i, hard: false }));
  const w = fork ? 560 : 370;
  return (
    <g>
      <path d="M-600 0V-540M600 0V-540M-600 -540H600" stroke="#334155" strokeWidth="16" strokeLinecap="square" />
      {signs.map((s) => (
        <g key={s.c}>
          <rect x={s.c - w / 2} y="-540" width={w} height="196" rx="26" fill={s.on ? "#2563eb" : s.hard ? "#fff7ea" : "#fff"} stroke={s.on ? "#101c38" : s.hard ? "#b45309" : "#2563eb"} strokeWidth="12" />
          <text x={s.c} y={fork ? -412 : -398} textAnchor="middle" fontSize={fork ? 108 : s.text.length > 3 ? 128 : 150} fontWeight="800" className="font-display" fill={s.on ? "#fff" : "#101c38"}>{s.text}</text>
        </g>
      ))}
    </g>
  );
}
