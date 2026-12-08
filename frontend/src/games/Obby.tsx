import { ArrowLeft, ArrowRight, ArrowUp, Play, Timer } from "lucide-react";
import { useRef, useState, type KeyboardEvent } from "react";
import { Ace } from "../components/Ace";
import { BIG, Chip, clock, f1, Header, ROOT, useFrame, useNarrow, useRepaint } from "./lib";
import { COINS, coins, jump, newObby, PLATFORMS, step, TUNE, type ObbyState } from "./obbyEngine";
import { Coin, GoalFlag, PlatformBlue, PlatformGold, PlatformGrass, Sprite } from "./sprites";

const PLATS = [PlatformGrass, PlatformBlue, PlatformGold];
const ACE = 74;
const CLOUD = "a22 22 0 0 1 40 -14a28 28 0 0 1 52 6a20 20 0 0 1 4 30h-94a18 18 0 0 1 -2 -22z";

/** A reward, not a lesson: one 60-second run after the daily goal. Decide who may open it on the server, not here. */
export function Obby({ onFinish, onExit }: { onFinish?: (r: { coins: number }) => void; onExit?: () => void }) {
  const [root, phone] = useNarrow();
  const [screen, setScreen] = useState<"ready" | "run" | "over">("ready");
  const game = useRef<ObbyState>(newObby());
  const held = useRef({ l: false, r: false });
  const told = useRef(false);
  const stage = useRef<HTMLDivElement>(null);
  const paint = useRepaint();
  const g = game.current;

  useFrame(screen === "run", (dt) => {
    step(g, Math.min(dt, 0.033), ((held.current.r ? 1 : 0) - (held.current.l ? 1 : 0)) as -1 | 0 | 1);
    if (g.over && !told.current) { told.current = true; setScreen("over"); onFinish?.({ coins: coins(g) }); }
    paint();
  });

  const start = () => { game.current = newObby(); held.current = { l: false, r: false }; told.current = false; setScreen("run"); stage.current?.focus(); };
  const key = (down: boolean) => (e: KeyboardEvent) => {
    const side = { ArrowLeft: "l", a: "l", ArrowRight: "r", d: "r" }[e.key] as "l" | "r" | undefined;
    if (side) { held.current[side] = down; e.preventDefault(); }
    if (down && screen === "run" && [" ", "ArrowUp", "w"].includes(e.key)) { if (!e.repeat) jump(g); e.preventDefault(); }
  };
  const hold = (side: "l" | "r") => ({ onPointerDown: () => { held.current[side] = true; }, onPointerUp: () => { held.current[side] = false; }, onPointerLeave: () => { held.current[side] = false; }, onPointerCancel: () => { held.current[side] = false; } });

  const W = phone ? 400 : 1120;
  const H = TUNE.viewH;
  const cam = Math.max(0, Math.min(TUNE.worldW - W, g.x - W * 0.35));
  const seen = (x: number, w = 0) => x < cam + W + 20 && x + w > cam - 20;
  const n = coins(g);
  return (
    <div ref={root} className={`${ROOT} relative`}>
      <Header title="Ace’s Obby" onExit={onExit}>
        <span role="img" aria-label={`${n} coins`} className="inline-flex h-10 items-center gap-[7px] rounded-full border-[1.5px] border-streak bg-amber-50 px-3 font-display text-[17px] font-extrabold tabular-nums"><Sprite name="coin" className="size-5" />{n}</span>
        <Chip icon={Timer} label={`${Math.ceil(g.left)} seconds left`} tone="text-blue-deep">{clock(Math.ceil(g.left))}</Chip>
      </Header>
      <div ref={stage} tabIndex={0} role="application" aria-label="Platform game. Arrow keys to run, space to jump." onKeyDown={key(true)} onKeyUp={key(false)} onBlur={() => { held.current = { l: false, r: false }; }}
        className="relative w-full touch-none overflow-hidden bg-[#cfe6ff] outline-offset-[-4px]" style={{ aspectRatio: `${W}/${H}` }}>
        <svg aria-hidden="true" viewBox={`${f1(cam * 0.35)} 0 ${W} ${H}`} preserveAspectRatio="none" className="absolute inset-0 size-full">
          <path fill="#fff" d={[[120, 80], [470, 52], [820, 96], [1180, 60], [1560, 84], [1940, 56], [2300, 90]].map(([x, y]) => `M${x} ${y}${CLOUD}`).join("")} />
          <path fill="#b4dcc6" d={`M-100 400V300${Array.from({ length: 13 }, (_, i) => `q110 ${i % 2 ? -100 : -60} 220 0`).join("")}V400Z`} />
        </svg>
        <svg aria-hidden="true" viewBox={`${f1(cam)} 0 ${W} ${H}`} preserveAspectRatio="none" className="absolute inset-0 size-full">
          {PLATFORMS.filter(([x, , w]) => seen(x, w)).map(([x, y, w, k]) => { const Plat = PLATS[k]; return <g key={x} transform={`translate(${x} ${y})`}><Plat w={w} /></g>; })}
          {COINS.map(([x, y], i) => !g.got.has(i) && seen(x) && <g key={i} transform={`translate(${x} ${y})`}><Coin /></g>)}
          <g transform="translate(3520 340)"><GoalFlag /></g>
        </svg>
        <div className="absolute aspect-square" style={{ left: `${((g.x - ACE / 2 - cam) / W) * 100}%`, top: `${((g.y - ACE * 0.86) / H) * 100}%`, width: `${(ACE / W) * 100}%`, transform: `rotate(${(g.air ? 8 : 4) * g.face}deg)` }}>
          <Ace skin="student" track={false} interactive={false} mood={g.air ? "excited" : "happy"} className="size-full" />
        </div>
        {screen === "ready" && (
          <div className="absolute inset-0 grid place-items-center bg-navy/55 p-4">
            <div className="flex w-full max-w-[400px] flex-col items-center gap-3 rounded-[22px] bg-white p-[22px] text-center">
              <h1 className="text-2xl font-extrabold tracking-[-0.02em]">60 seconds, all yours</h1>
              <p className="leading-normal text-slate-600">{phone ? "Use the arrows to run and Jump to jump." : "Run with the arrow keys. Jump with space."} Each flag adds {TUNE.flagBonus} coins. If you fall, you start from the last platform.</p>
              <button type="button" onClick={start} className={BIG}><Play className="size-[18px]" fill="currentColor" aria-hidden="true" />Start running</button>
            </div>
          </div>
        )}
      </div>
      {phone ? (
        <div className="flex flex-1 select-none items-center justify-between gap-4 border-t border-line bg-white px-[18px] pb-[26px] pt-5">
          <div className="flex gap-2.5">
            <button type="button" aria-label="Run left" {...hold("l")} className="grid size-[76px] touch-none place-items-center rounded-[22px] border-2 border-slate-300 bg-sky shadow-[0_4px_0_#cbd5e1]"><ArrowLeft className="size-[30px]" aria-hidden="true" /></button>
            <button type="button" aria-label="Run right" {...hold("r")} className="grid size-[76px] touch-none place-items-center rounded-[22px] border-2 border-slate-300 bg-sky shadow-[0_4px_0_#cbd5e1]"><ArrowRight className="size-[30px]" aria-hidden="true" /></button>
          </div>
          <button type="button" onPointerDown={() => jump(g)} className="flex h-[88px] w-28 touch-none flex-col items-center justify-center gap-0.5 rounded-[26px] bg-blue-deep font-display text-[17px] font-bold text-white shadow-[0_5px_0_#1b46a8]"><ArrowUp className="size-7" aria-hidden="true" />Jump</button>
        </div>
      ) : (
        <div className="flex flex-1 flex-wrap items-center justify-center gap-[22px] border-t border-line bg-white p-3.5 text-[15px] text-slate-600">
          {[["←", "Run left"], ["→", "Run right"], ["Space", "Jump"]].map(([k, t]) => <span key={k} className="flex items-center gap-2"><kbd className="grid h-9 min-w-11 place-items-center rounded-[9px] border-[1.5px] border-b-4 border-slate-300 px-2.5 font-sans font-bold text-navy">{k}</kbd>{t}</span>)}
        </div>
      )}
      {screen === "over" && (
        <div className="absolute inset-x-0 bottom-0 top-16 grid place-items-center bg-navy/60 p-5">
          <div className="flex w-full max-w-[440px] flex-col items-center gap-3.5 rounded-3xl bg-white px-6 py-[26px] text-center">
            <Ace skin="student" mood="proud" intro="celebrate" className="size-[100px]" />
            <h1 className="text-[30px] font-extrabold tracking-[-0.02em]">{n === 1 ? "1 coin" : `${n} coins`}</h1>
            <p className="leading-normal text-slate-600">The obby opens again after tomorrow’s goal.</p>
            <button type="button" onClick={onExit} className={`${BIG} w-full`}>Back to studying</button>
          </div>
        </div>
      )}
    </div>
  );
}
