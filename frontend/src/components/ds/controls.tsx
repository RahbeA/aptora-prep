import { Check, Flag, Timer as TimerIcon, X } from "lucide-react";
import type { ReactNode } from "react";

/** On/off switch. Renders a real checkbox-role button. */
export function Switch({ checked, onChange, label }: { checked: boolean; onChange: (v: boolean) => void; label: string }) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={label}
      onClick={() => onChange(!checked)}
      className={`flex h-[26px] w-11 shrink-0 cursor-pointer rounded-full p-[3px] transition-colors ${checked ? "justify-end bg-blue-deep" : "justify-start bg-slate-300"}`}
    >
      <span className="size-5 rounded-full bg-white shadow-sm" />
    </button>
  );
}

/** Small segmented control, e.g. SAT | ACT. */
export function Segmented<T extends string>({ value, options, onChange, label }: { value: T; options: { value: T; label: string }[]; onChange: (v: T) => void; label: string }) {
  return (
    <div role="radiogroup" aria-label={label} className="inline-flex rounded-[10px] border border-line bg-white p-1">
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          role="radio"
          aria-checked={o.value === value}
          onClick={() => onChange(o.value)}
          className={`cursor-pointer rounded-[7px] px-3.5 py-1.5 text-[13px] font-bold ${o.value === value ? "bg-navy text-white" : "text-slate hover:text-navy"}`}
        >
          {o.label}
        </button>
      ))}
    </div>
  );
}

/** Pill filters. Single-select. */
export function FilterChips<T extends string>({ value, options, onChange, label }: { value: T; options: { value: T; label: string }[]; onChange: (v: T) => void; label: string }) {
  return (
    <div role="group" aria-label={label} className="flex flex-wrap gap-1.5">
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          aria-pressed={o.value === value}
          onClick={() => onChange(o.value)}
          className={`min-h-[34px] cursor-pointer rounded-full border px-3 text-[13px] font-semibold transition ${
            o.value === value ? "border-navy bg-navy text-white" : "border-line bg-white text-slate-600 hover:border-slate-300"
          }`}
        >
          {o.label}
        </button>
      ))}
    </div>
  );
}

export type ChoiceState = "default" | "selected" | "correct" | "incorrect";

/**
 * One answer option. Pass `radio` when the choices sit in a role="radiogroup"; otherwise it is a toggle
 * button. Once graded it keeps its letter and adds a check or cross plus a text label, so the result
 * isn't shown by color alone. A graded choice that can't be clicked renders as plain content.
 */
export function AnswerChoice({ letter, state = "default", onClick, disabled, radio = false, children }: { letter: string; state?: ChoiceState; onClick?: () => void; disabled?: boolean; radio?: boolean; children: ReactNode }) {
  const graded = state === "correct" || state === "incorrect";
  const box = {
    default: "border-line bg-white",
    selected: "border-blue-deep bg-sky",
    correct: "border-green-600 bg-green-50",
    incorrect: "border-red-400 bg-red-50",
  }[state];
  const dot = {
    default: "border-[1.5px] border-line text-slate",
    selected: "bg-blue-deep text-white",
    correct: "bg-green-600 text-white",
    incorrect: "bg-red-500 text-white",
  }[state];
  const body = (
    <>
      <span className={`grid size-7 shrink-0 place-items-center rounded-full text-xs font-bold ${dot}`}>{letter}</span>
      <span className="min-w-0 flex-1">{children}</span>
      {state === "correct" && <span className="flex shrink-0 items-center gap-1 text-xs font-semibold text-green-700"><Check className="size-4" aria-hidden="true" />Correct answer</span>}
      {state === "incorrect" && <X className="size-4 shrink-0 text-red-600" aria-hidden="true" />}
    </>
  );
  const cls = `flex w-full items-center gap-3 rounded-xl border-[1.5px] px-3.5 py-3 text-left text-[15px] text-navy transition ${box}`;
  if (!onClick || (graded && disabled)) return <div className={cls}>{body}</div>;
  const aria = radio ? { role: "radio", "aria-checked": state === "selected" } : { "aria-pressed": state === "selected" };
  return (
    <button type="button" {...aria} onClick={onClick} disabled={disabled} className={`${cls} cursor-pointer disabled:cursor-default ${state === "default" ? "enabled:hover:border-blue" : ""}`}>
      {body}
    </button>
  );
}

const mmss = (s: number) => `${String(Math.floor(Math.max(0, s) / 60)).padStart(2, "0")}:${String(Math.max(0, s) % 60).padStart(2, "0")}`;

/** Countdown display. Turns red and large under `warnAt` seconds. */
export function Timer({ seconds, warnAt = 120, hidden = false }: { seconds: number; warnAt?: number; hidden?: boolean }) {
  if (hidden) return null;
  const warn = seconds <= warnAt;
  return (
    <span role="timer" aria-label={`${Math.floor(seconds / 60)} minutes ${seconds % 60} seconds left`} className="tabular-nums">
      {warn ? (
        <span className="font-display text-xl font-extrabold text-red-600">{mmss(seconds)}</span>
      ) : (
        <span className="flex items-center gap-1.5 font-semibold text-slate-600"><TimerIcon className="size-[17px]" aria-hidden="true" />{mmss(seconds)}</span>
      )}
    </span>
  );
}

export function FlagButton({ flagged, onChange }: { flagged: boolean; onChange: (v: boolean) => void }) {
  return (
    <button
      type="button"
      aria-pressed={flagged}
      onClick={() => onChange(!flagged)}
      className={`flex h-[34px] cursor-pointer items-center gap-1.5 rounded-[9px] border px-2.5 text-[13px] font-semibold transition ${
        flagged ? "border-amber-500 bg-[#fffaf0] text-amber-700" : "border-line bg-white text-slate-600 hover:border-slate-300"
      }`}
    >
      <Flag className="size-3.5" aria-hidden="true" />
      {flagged ? "Flagged" : "Flag"}
    </button>
  );
}

/** Number with a label and optional change line. */
export function StatTile({ label, value, delta, tone = "neutral" }: { label: string; value: ReactNode; delta?: ReactNode; tone?: "up" | "down" | "neutral" }) {
  const deltaColor = tone === "up" ? "text-green-600" : tone === "down" ? "text-red-600" : "text-slate";
  return (
    <div className="rounded-2xl border border-line bg-white p-4">
      <p className="text-xs text-slate">{label}</p>
      <p className="mt-0.5 font-display text-2xl font-extrabold">{value}</p>
      {delta && <p className={`text-xs font-semibold ${deltaColor}`}>{delta}</p>}
    </div>
  );
}

/** Tooltip-style navy label (static; wrap with your own trigger). */
export function Tip({ children }: { children: ReactNode }) {
  return <span className="rounded-lg bg-navy px-[9px] py-1.5 text-xs text-white">{children}</span>;
}
