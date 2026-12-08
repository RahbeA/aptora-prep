/** The Ace's Obby reward card at the top of the Games page. The server decides the state. */
import { CircleCheck, Lock, LockOpen } from "lucide-react";
import { Link } from "react-router";
import { Ace } from "../components/Ace";
import type { ObbyStatus } from "../lib/progress";
import { paths } from "../routes";

const PRIMARY = "btn btn-primary mt-1.5 min-h-[52px] self-stretch rounded-[14px] px-6 font-display text-[17px] font-bold shadow-[0_4px_0_#1b46a8] sm:self-start";
const SECONDARY = "btn btn-secondary mt-1.5 min-h-12 self-stretch rounded-xl px-4 text-sm font-semibold sm:self-start";
const COIN = "M0 -5V5";

function Scene({ open }: { open: boolean }) {
  return (
    <svg viewBox="0 0 400 240" preserveAspectRatio="xMidYMid slice" className="absolute inset-0 size-full" style={open ? undefined : { filter: "grayscale(0.85) opacity(0.75)" }}>
      <circle cx="338" cy="46" r="24" fill="#fcd34d" />
      <path d="M0 190Q70 110 150 180T300 168T400 180V240H0Z" fill="#a5d8b9" />
      <g transform="translate(-10 196)"><rect width="140" height="90" rx="10" fill="#15803d" /><rect width="140" height="16" rx="8" fill="#4ade80" /></g>
      <g transform="translate(168 156)"><rect width="92" height="30" rx="10" fill="#1b46a8" /><rect width="92" height="16" rx="8" fill="#3478f6" /></g>
      <g transform="translate(296 112)"><rect width="92" height="30" rx="10" fill="#b45309" /><rect width="92" height="16" rx="8" fill="#fbbf24" /></g>
      {[[192, 130], [236, 130], [342, 84]].map(([x, y]) => (
        <g key={x} transform={`translate(${x} ${y})`}><circle r="12" fill="#fbbf24" stroke="#b45309" strokeWidth="3.5" /><path d={COIN} stroke="#b45309" strokeWidth="3" strokeLinecap="round" /></g>
      ))}
    </svg>
  );
}

export function ObbyCard({ s }: { s: ObbyStatus }) {
  const locked = s.state === "locked";
  const open = s.state === "open";
  const left = Math.max(0, s.goal_minutes - s.minutes_today);
  const coins = s.coins_today ?? 0;
  const Icon = locked ? Lock : open ? LockOpen : CircleCheck;
  return (
    <section aria-labelledby="obby-h" className="flex flex-col overflow-hidden rounded-3xl border border-line bg-white sm:flex-row">
      <div aria-hidden="true" className={`relative h-[170px] shrink-0 overflow-hidden sm:h-auto sm:min-h-[220px] sm:w-[380px] ${open ? "bg-[#cfe6ff]" : "bg-[#e6eaf0]"}`}>
        <Scene open={open} />
        <span className="absolute bottom-[14%] left-[14%] block size-[84px]">
          <Ace skin="student" mood={locked ? "sleepy" : open ? "excited" : "idle"} intro={open ? "cheer" : undefined} track={false} className="size-[84px]" />
        </span>
      </div>
      <div className="flex min-w-0 flex-1 flex-col justify-center gap-2.5 p-[18px] sm:px-[30px] sm:py-[26px]">
        <span className={`inline-flex items-center gap-1.5 self-start text-sm font-bold ${open ? "text-green-700" : "text-slate-600"}`}><Icon className="size-[17px]" aria-hidden="true" />{locked ? "Locked" : open ? "Unlocked" : "Played today"}</span>
        <h2 id="obby-h" className="text-balance font-display text-[22px] font-extrabold leading-tight tracking-[-0.02em] sm:text-[26px]">
          {locked ? "Finish today’s goal to unlock" : open ? "You earned a run" : coins === 1 ? "1 coin collected" : `${coins} coins collected`}
        </h2>
        <p className="text-[15px] leading-normal text-slate-600">
          {locked
            ? `Ace’s Obby opens when you hit ${s.goal_minutes} minutes. You have ${left} to go.`
            : open
              ? `You hit your ${s.goal_minutes}-minute goal. Take 60 seconds in Ace’s Obby.`
              : "Ace’s Obby opens again when you hit tomorrow’s goal."}
        </p>
        {locked && (
          <div className="flex flex-col gap-1.5">
            <div role="progressbar" aria-label="Today’s goal" aria-valuemin={0} aria-valuemax={s.goal_minutes} aria-valuenow={Math.min(s.minutes_today, s.goal_minutes)} className="h-2.5 overflow-hidden rounded-full bg-[#eef4ff]">
              <div className="h-full rounded-full bg-[#3478f6]" style={{ width: `${Math.min(100, (s.minutes_today / s.goal_minutes) * 100)}%` }} />
            </div>
            <span className="text-sm font-semibold text-slate-600">{Math.min(s.minutes_today, s.goal_minutes)} of {s.goal_minutes} minutes today</span>
          </div>
        )}
        {locked ? (
          <Link to={paths.practice} className={PRIMARY}>Keep studying</Link>
        ) : open ? (
          <Link to="/app/games/obby" className={PRIMARY}>Play Ace’s Obby</Link>
        ) : (
          <Link to={paths.aceCustomize} className={SECONDARY}>Customize Ace</Link>
        )}
      </div>
    </section>
  );
}
