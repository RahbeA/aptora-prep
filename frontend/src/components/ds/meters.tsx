/** Mastery, difficulty and progress indicators. Blue while learning, navy once mastered. */

export type MasteryLevel = 0 | 1 | 2 | 3;
export const masteryNames = ["Not started", "Familiar", "Proficient", "Mastered"] as const;

/** Three segments. 0 = not started, 1 familiar, 2 proficient, 3 mastered (navy). */
export function MasteryMeter({ level, size = "sm", showLabel = false }: { level: MasteryLevel; size?: "sm" | "md"; showLabel?: boolean }) {
  const dim = size === "md" ? "h-[9px] w-[18px]" : "h-2 w-4";
  const on = level === 3 ? "bg-navy" : "bg-blue";
  return (
    <span className="inline-flex items-center gap-2">
      <span className="flex gap-[3px]" role="img" aria-label={`Mastery: ${masteryNames[level]}`}>
        {[1, 2, 3].map((i) => (
          <span key={i} className={`${dim} rounded-[2px] ${i <= level ? on : "bg-line"}`} />
        ))}
      </span>
      {showLabel && <span className="text-sm">{masteryNames[level]}</span>}
    </span>
  );
}

export type Difficulty = "easy" | "medium" | "hard";
const DIFF = { easy: [1, "bg-green-600", "Easy"], medium: [2, "bg-amber-600", "Medium"], hard: [3, "bg-red-600", "Hard"] } as const;

export function DifficultyMeter({ level, showLabel = true }: { level: Difficulty; showLabel?: boolean }) {
  const [n, color, label] = DIFF[level];
  return (
    <span className="inline-flex items-center gap-1.5 text-[13px] font-semibold">
      <span className="flex gap-0.5" role="img" aria-label={`Difficulty: ${label}`}>
        {[1, 2, 3].map((i) => <span key={i} className={`h-3 w-1.5 rounded-[2px] ${i <= n ? color : "bg-line"}`} />)}
      </span>
      {showLabel && label}
    </span>
  );
}

/** Two-part bar: mastered (navy) then in progress (blue), as percentages of the whole. */
export function ProgressBar({ mastered, inProgress = 0, label, className = "" }: { mastered: number; inProgress?: number; label?: string; className?: string }) {
  const m = Math.max(0, Math.min(100, mastered));
  const p = Math.max(0, Math.min(100 - m, inProgress));
  return (
    <span
      role="progressbar"
      aria-label={label ?? "Progress"}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={Math.round(m + p)}
      className={`flex h-2 overflow-hidden rounded-full bg-sky ${className}`}
    >
      <span className="bg-navy" style={{ width: `${m}%` }} />
      <span className="bg-blue" style={{ width: `${p}%` }} />
    </span>
  );
}
