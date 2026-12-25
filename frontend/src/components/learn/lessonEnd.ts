/** Pure rules for how a lesson starts, counts and ends (pages/app/Lesson.tsx). No imports, so node:test can load it. */

type StepLike = { kind: string; label: string; last?: unknown };

/** A strategy lesson opens on a plain-text step the content labels "Trap spotlight": name it for what it is. */
export const stepLabel = (s: StepLike) => (s.kind === "idea" && s.label === "Trap spotlight" ? "Start here" : s.label);

/** Where the player opens. `n` steps; index `n` is the Complete screen.
 *  Back from a finished mastery check (`afterCheck`): the step after it, or the Complete screen if the lesson was already finished. */
export function startStep(steps: StepLike[], saved: number, completed: boolean, afterCheck: boolean): number {
  const n = steps.length;
  const at = Math.max(0, Math.min(saved, n - 1));
  const s = steps[at];
  if (afterCheck && s?.kind === "mastery" && s.last) {
    if (completed) return n;
    if (at < n - 1) return at + 1;
  }
  return completed ? 0 : at;
}

export type Lead = "check" | "pick" | "next" | "path";
/** The Complete screen's one main button: the mastery check if it was skipped, else the recommender's pick,
 *  else the next lesson, else the course path. A diagnostic never outranks the next lesson. */
export function completeLead(o: { hasCheck: boolean; checkTaken: boolean; pickKind: string | null; hasNext: boolean }): Lead {
  if (o.hasCheck && !o.checkTaken) return "check";
  if (o.pickKind && !(o.pickKind === "diagnostic" && o.hasNext)) return "pick";
  return o.hasNext ? "next" : "path";
}

/** One short line per level: what it means and what gets you to the next one. */
export const LEVEL_NOTE: Record<string, string> = {
  Familiar: "Familiar means you finished the lesson and answered its knowledge checks. Getting medium and hard practice questions right moves you up to Proficient.",
  Proficient: "Proficient means you get most medium and hard questions right. Getting hard ones right again a week later makes it Mastered.",
  Mastered: "Mastered means you got hard questions right, and did it again a week later.",
};
