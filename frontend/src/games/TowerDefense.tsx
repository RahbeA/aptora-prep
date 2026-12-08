import { ArrowRight, Check, Flag, Heart, MousePointerClick, Pause, Play, RotateCcw, Sparkles, Waves, X, Zap } from "lucide-react";
import { useRef, useState } from "react";
import { Ace } from "../components/Ace";
import { TOWER_QUESTIONS, TRAPS } from "./content";
import { Answers, BIG, Chip, f1, Header, Pill, ROOT, Tally, Tiles, useFrame, useLater, useNarrow, useRepaint } from "./lib";
import { Base, CritBurst, Flip, Flowers, Halfsy, Rock, Sprite, TowerCompass, TowerEraser, TowerPad, TowerPencil, Tree, Wobble, type TrapPose } from "./sprites";
import { answer, build, frontEnemy, MAP_PHONE, MAP_WIDE, nameTrap, newTowerGame, nextQuestion, padFree, pointAt, step, TOWERS, TUNE, type Enemy, type TowerKind, type TowerMap, type TowerState } from "./towerEngine";
import { PHONE, WIDE } from "./towerScenery";
import type { GameProps, TrapQuestion } from "./types";

const FOES = [Flip, Halfsy, Wobble];
const KITS = [TowerPencil, TowerCompass, TowerEraser];
const PROPS: Record<string, typeof Tree> = { tree: Tree, rock: Rock, flowers: Flowers };
/** Crop that fits a trap character with a little air. */
const CREW_BOX = "-50 -64 100 102";

type Panel = "ready" | "ask" | "weak" | "hit" | "miss" | "over";

/** Enemies are mistakes. Right answers power the towers, and naming the mistake lands a critical hit. */
export function TowerDefense({ questions = TOWER_QUESTIONS, onFinish, onExit, xp }: GameProps & { questions?: TrapQuestion[] }) {
  const [root, phone] = useNarrow();
  const map = phone ? MAP_PHONE : MAP_WIDE;
  const game = useRef<TowerState>(newTowerGame());
  const tally = useRef(new Tally());
  const [panel, setPanel] = useState<Panel>("ready");
  const [asked, setAsked] = useState<TrapQuestion | null>(null);
  const [crit, setCrit] = useState(false);
  const [placing, setPlacing] = useState<TowerKind | null>(null);
  const paint = useRepaint();
  const later = useLater();
  const g = game.current;
  const live = panel !== "ready" && panel !== "over";
  const paused = panel === "weak" || panel === "miss" || placing !== null;

  useFrame(live, (dt) => {
    step(game.current, map, dt, paused);
    if (game.current.over) { setPanel("over"); setPlacing(null); tally.current.finish(game.current.over === "won", onFinish); }
    paint();
  });

  const start = () => { game.current = newTowerGame(); tally.current = new Tally(); setPlacing(null); setPanel("ask"); };
  // The question is locked in once it's answered, even if another enemy takes the lead while the fix is on screen.
  const q = panel === "ask" || !asked ? nextQuestion(g, questions) : asked;
  const trap = TRAPS[q.trap];
  const pick = (i: number) => {
    const ok = i === q.answer;
    tally.current.add(q, ok);
    setAsked(q);
    answer(g, q, ok);
    setPanel(ok ? "weak" : "miss");
  };
  const name = (i: number) => {
    const ok = i === q.trap;
    nameTrap(g, ok);
    setCrit(ok);
    setPanel("hit");
    later(1900, () => setPanel((p) => (p === "hit" ? "ask" : p)));
  };
  const won = g.over === "won";
  const note = placing !== null ? (g.energy >= TOWERS[placing].cost ? "Pick an open pad" : "Not enough energy") : panel === "weak" || panel === "miss" ? "Paused" : g.note;
  const NoteIcon = placing !== null ? MousePointerClick : panel === "weak" || panel === "miss" ? Pause : Flag;
  const wave = Math.max(1, g.wave);
  const pct = (v: number, of: number) => `${((v / of) * 100).toFixed(2)}%`;

  return (
    <div ref={root} className={ROOT}>
      <Header title={phone ? "Defense" : "Tower defense"} onExit={onExit}>
        <Chip icon={Heart} label={`${g.hearts} base hearts left`} tone="text-red-600" fill>{g.hearts}</Chip>
        <Chip icon={Waves} label={`Wave ${wave} of ${TUNE.waves.length}`} tone="text-teal-700">{phone ? `${wave}/${TUNE.waves.length}` : `Wave ${wave} of ${TUNE.waves.length}`}</Chip>
        <Chip icon={Zap} label={`${g.energy} energy`} tone="text-blue-deep">{g.energy}</Chip>
      </Header>
      <main className={`flex flex-1 ${phone ? "flex-col" : "flex-row"}`}>
        <section className={`flex min-w-0 flex-col ${phone ? "" : "flex-1"}`}>
          <div className="relative overflow-hidden bg-[#8fd19e]">
            <Board g={g} map={map} phone={phone} placing={placing} moving={live && !paused} />
            <div className="absolute aspect-square" style={{ left: pct(map.base[0] - 92 * map.baseScale - (phone ? 4 : 0), map.W), top: pct(map.base[1] + 22 * map.baseScale, map.H), width: pct(phone ? 62 : 78, map.W) }}>
              <Ace skin="student" track={false} interactive={false} mood={g.over === "lost" || panel === "miss" ? "surprised" : won ? "proud" : panel === "hit" ? "excited" : "focused"} className="size-full" />
            </div>
            {live && map.pads.map((p, i) => {
              const free = padFree(g, i);
              return (
                <button key={i} type="button" disabled={!free || placing === null} onClick={() => { if (placing !== null && build(g, i, placing)) setPlacing(null); }}
                  aria-label={free ? (placing !== null ? `Build ${TOWERS[placing].name} on pad ${i + 1}` : `Open pad ${i + 1}`) : `Pad ${i + 1}, ${TOWERS[g.towers.find((t) => t.pad === i)!.kind].name}`}
                  className="absolute min-h-11 min-w-11 -translate-1/2 rounded-full enabled:cursor-pointer" style={{ left: pct(p[0], map.W), top: pct(p[1], map.H), width: pct(84 * map.scale, map.W), height: pct(66 * map.scale, map.H) }} />
              );
            })}
            <div aria-live="polite">{live && note && <p className="absolute left-1/2 top-3 flex -translate-x-1/2 items-center gap-[7px] whitespace-nowrap rounded-full bg-navy px-3.5 py-2 text-sm font-bold text-white"><NoteIcon className="size-4" aria-hidden="true" />{note}</p>}</div>
          </div>
          <div className={`flex items-start gap-2 border-t border-line bg-white px-3 py-2.5 ${phone ? "" : "flex-1"}`}>
            {TOWERS.map((t, i) => {
              const can = g.energy >= t.cost && map.pads.some((_, j) => padFree(g, j));
              const on = placing === i;
              return (
                <button key={t.name} type="button" aria-pressed={on} aria-disabled={!live || (!can && !on)} aria-label={`${t.name} tower, ${t.does}, costs ${t.cost} energy${can ? "" : ", not available yet"}`}
                  onClick={() => { if (live && (can || on)) setPlacing(on ? null : (i as TowerKind)); }}
                  className={`flex min-h-[60px] min-w-0 flex-1 cursor-pointer gap-x-2.5 gap-y-0.5 rounded-[14px] border-2 px-2.5 py-2 text-left ${phone ? "flex-col items-start" : "items-center"} ${on ? "border-blue-deep bg-sky" : "border-slate-300 bg-white"} ${can || on ? "" : "opacity-55"}`}>
                  <Sprite name={t.sprite} box="-44 -54 88 70" aim={i === 1 ? -60 : -16} className="h-[38px] w-12 shrink-0" />
                  <span className="flex min-w-0 flex-col"><span className="font-display text-[15px] font-bold leading-tight">{t.name}</span>{!phone && <span className="text-[13px] leading-tight text-slate-600">{t.does}</span>}</span>
                  <span className={`inline-flex items-center gap-[3px] font-display text-[15px] font-extrabold text-blue-700 ${phone ? "" : "ml-auto"}`}><Zap className="size-[15px]" aria-hidden="true" />{t.cost}</span>
                </button>
              );
            })}
          </div>
        </section>

        <section className={`flex flex-col gap-3.5 bg-canvas ${phone ? "border-t border-line p-4" : "w-[420px] shrink-0 justify-center border-l border-line p-6"}`}>
          {panel === "ready" && (
            <>
              <div><h1 className="text-[26px] font-extrabold tracking-[-0.02em]">Defend the base</h1><p className="mt-1 text-[15px] text-slate-600">Three mistakes are coming for it. Answer right to power your towers.</p></div>
              {TRAPS.map((m) => (
                <div key={m.who} className="flex items-center gap-3.5 rounded-2xl border border-line bg-white px-3.5 py-3">
                  <Sprite name={m.sprite} box={CREW_BOX} className="size-16 shrink-0" />
                  <span className="flex flex-col"><span className="font-display text-[17px] font-bold">{m.who}</span><span className="text-[15px] leading-snug text-slate-600">{m.does}</span></span>
                </div>
              ))}
              <button type="button" onClick={start} className={BIG}><Play className="size-[18px]" fill="currentColor" aria-hidden="true" />Start wave 1</button>
            </>
          )}
          {panel === "ask" && (
            <>
              <div className="flex items-center gap-2.5"><Sprite name={trap.sprite} box={CREW_BOX} className="size-12 shrink-0" /><span className="text-[15px] font-bold">{trap.who} <span className="font-medium text-slate-600">is in front</span></span></div>
              <h1 className={`font-extrabold leading-tight ${phone ? "text-[28px]" : "text-[34px]"}`}>{q.text}</h1>
              <Answers q={q} picked={null} onPick={pick} />
            </>
          )}
          {panel === "weak" && (
            <>
              <Pill icon={Check} tone="good">Right. Weak spot open</Pill>
              <h1 className="text-[26px] font-extrabold tracking-[-0.02em]">Someone answered {q.options[q.trapOption]}. What went wrong?</h1>
              {TRAPS.map((m, i) => <button key={m.name} type="button" onClick={() => name(i)} className="min-h-[60px] cursor-pointer rounded-[14px] border-2 border-slate-300 bg-white px-4 py-2.5 text-left font-semibold hover:border-blue">{m.name}</button>)}
            </>
          )}
          {(panel === "hit" || panel === "miss") && (
            <div aria-live="polite" className="flex flex-col gap-3">
              {panel === "miss" ? <Pill icon={X} tone="bad">{trap.who} rushes ahead</Pill> : crit ? <Pill icon={Sparkles} tone="gold">Critical hit</Pill> : <Pill icon={Check} tone="good">Towers powered</Pill>}
              <div className="flex items-center gap-3">
                <Sprite name={trap.sprite} pose={panel === "miss" ? "rush" : "hurt"} box={CREW_BOX} className="size-[72px] shrink-0" />
                <h1 className="text-[26px] font-extrabold tracking-[-0.02em]">{panel === "miss" ? `The answer is ${q.options[q.answer]}` : crit ? `${trap.who} takes ${TUNE.critDamage} extra damage` : `It was: ${trap.name.toLowerCase()}`}</h1>
              </div>
              <p className="leading-relaxed text-slate-700">{q.why}</p>
              {panel === "hit" ? <p className="flex items-center gap-1.5 font-display text-xl font-extrabold text-blue-700"><Zap className="size-5" aria-hidden="true" />+{crit ? TUNE.energyNamed : TUNE.energyRight} energy</p>
                : <button type="button" onClick={() => setPanel("ask")} className={`${BIG} self-start`}>Keep defending<ArrowRight className="size-[18px]" aria-hidden="true" /></button>}
            </div>
          )}
          {panel === "over" && (
            <>
              <div className="flex items-center gap-3.5"><Ace skin="student" mood={won ? "proud" : "encouraging"} intro={won ? "celebrate" : "wave"} className="size-[84px] shrink-0" /><div><h1 className="text-[28px] font-extrabold tracking-[-0.02em]">{won ? "Base defended" : "They got through"}</h1><p className="mt-1 text-[15px] text-slate-600">{won ? `All ${TUNE.waves.length} waves cleared with ${g.hearts} ${g.hearts === 1 ? "heart" : "hearts"} left.` : `You held until wave ${wave}. Work on one mistake, then come back for them.`}</p></div></div>
              <Tiles xp={xp} items={[["Accuracy", `${tally.current.accuracy}%`], ["Traps named", `${g.named} of ${tally.current.correct}`]]} />
              <button type="button" onClick={start} className={BIG}><RotateCcw className="size-[18px]" aria-hidden="true" />{won ? "Play again" : "Try again"}</button>
              <button type="button" onClick={onExit} className="btn btn-secondary min-h-[52px]">All games</button>
            </>
          )}
        </section>
      </main>
    </div>
  );
}

const poseOf = (e: Enemy): TrapPose => (e.hurt > 0 ? "hurt" : e.slow > 0 ? "slowed" : e.rush > 0 ? "rush" : "walk");

/** The board on its own. Draw order is by y, so things lower on the map sit in front. */
function Board({ g, map, phone, placing, moving }: { g: TowerState; map: TowerMap; phone: boolean; placing: TowerKind | null; moving: boolean }) {
  const scenery = phone ? PHONE : WIDE;
  const k = map.scale;
  const road = `M${map.path.map((p) => p.join(" ")).join("L")}`;
  const front = frontEnemy(g);
  const open = map.pads.find((_, i) => padFree(g, i));
  const foes = [...g.beaten.map((e) => ({ e, gone: e.left })), ...g.enemies.map((e) => ({ e, gone: 0 }))].map((x) => ({ ...x, p: pointAt(map, x.e.at) })).sort((a, b) => a.p[1] - b.p[1]);
  return (
    <svg role="img" aria-label={`${g.enemies.length} enemies on the path. ${g.towers.length} towers built. ${g.hearts} hearts left.`} viewBox={`0 0 ${map.W} ${map.H}`} className="block h-auto w-full">
      <rect width={map.W} height={map.H} fill="#8fd19e" />
      {scenery.grass.map(([cx, cy, rx, ry, light], i) => <ellipse key={i} cx={cx} cy={cy} rx={rx} ry={ry} fill={light ? "#99d8a7" : "#86c995"} />)}
      {scenery.props.map(([n, x, y, s], i) => { const Prop = PROPS[n]; return <g key={i} transform={`translate(${x} ${y}) scale(${s})`}><Prop /></g>; })}
      <g fill="none" strokeLinejoin="round" strokeLinecap="round">
        <path d={road} stroke="#c99c5c" strokeWidth={66 * k} /><path d={road} stroke="#f3d9a4" strokeWidth={54 * k} /><path d={road} stroke="#e2bf82" strokeWidth="3" strokeDasharray="3 22" />
      </g>
      <g transform={`translate(${map.base.join(" ")}) scale(${map.baseScale})`}><Base pose={g.hearts <= 0 ? "lost" : g.hearts < TUNE.hearts ? "hurt" : "ok"} /></g>
      {map.pads.map((p, i) => <g key={i} transform={`translate(${p.join(" ")}) scale(${k})`}><TowerPad pose={!padFree(g, i) ? "taken" : placing !== null ? "ready" : "open"} /></g>)}
      {placing !== null && open && <circle cx={open[0]} cy={open[1]} r={map.range} fill="#2563eb" fillOpacity="0.1" stroke="#1d4ed8" strokeWidth="3" strokeDasharray="10 8" />}
      {foes.map(({ e, gone, p }) => {
        const Foe = FOES[e.kind];
        const w = moving && !gone ? Math.sin(g.time * (e.rush > 0 ? 15 : 8.5) + e.id) : 0;
        const bar = [-56, -46, -66][e.kind];
        return (
          <g key={e.id} transform={`translate(${f1(p[0])} ${f1(p[1] - 16 * k - Math.abs(w) * 4)}) scale(${k})`} opacity={gone ? Math.min(1, gone * 3) : 1}>
            {front === e && <ellipse cx="0" cy="29" rx="40" ry="15" fill="none" stroke="#101c38" strokeWidth="4" />}
            <Foe pose={gone ? "beaten" : poseOf(e)} f1={w > 0 ? -w * 4 : 0} f2={w < 0 ? w * 4 : 0} />
            {!gone && <><rect x="-27" y={bar} width="54" height="10" rx="5" fill="#101c38" /><rect x="-25" y={bar + 2} width={Math.max(0, (e.hp / e.max) * 50)} height="6" rx="3" fill={e.hp / e.max > 0.5 ? "#4ade80" : "#fbbf24"} /></>}
          </g>
        );
      })}
      {[...g.towers].sort((a, b) => map.pads[a.pad][1] - map.pads[b.pad][1]).map((t) => {
        const Kit = KITS[t.kind];
        const p = map.pads[t.pad];
        return <g key={t.pad} transform={`translate(${p[0]} ${p[1] - 8 * k}) scale(${k})`}><Kit pose={t.firing > 0 ? "fire" : "idle"} aim={Math.round(t.aim ?? -20)} /></g>;
      })}
      {g.shots.map((s, i) => s.kind === 1
        ? <circle key={i} cx={s.from[0]} cy={s.from[1]} r={map.range * (1 - s.left)} fill="none" stroke="#2563eb" strokeWidth={8 * k} opacity={Math.min(0.7, s.left * 3)} />
        : <path key={i} d={`M${f1(s.from[0])} ${f1(s.from[1] - 22 * k)}L${f1(s.to[0])} ${f1(s.to[1] - 16 * k)}`} stroke={s.kind === 2 ? "#f472b6" : "#f59e0b"} strokeWidth={(s.kind === 2 ? 12 : 7) * k} strokeLinecap="round" opacity="0.9" />)}
      {g.crit && (() => { const p = pointAt(map, g.crit.at); return <g transform={`translate(${f1(Math.max(48 * k, p[0]))} ${f1(Math.max(50 * k, p[1] - 84 * k))}) scale(${k * 0.9})`}><CritBurst /></g>; })()}
    </svg>
  );
}
