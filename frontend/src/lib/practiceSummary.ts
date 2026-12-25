/** Words for the end-of-set summary. Every number comes straight from the finish API: nothing is estimated here. */

export type Goal = { added_minutes: number; today_minutes: number; goal_minutes: number };
export type SkillScore = { name: string; right: number; total: number };

/** One line on what this set did for today's study goal. */
export function goalLine(g: Goal): string {
  const done = g.today_minutes >= g.goal_minutes;
  const added = g.added_minutes > 0 ? `+${g.added_minutes} min toward today's goal. ` : "";
  if (done) return `${added}Today's ${g.goal_minutes} min goal is done.`;
  return `${added}${g.today_minutes} of ${g.goal_minutes} min so far today.`;
}

/** "Sentence boundaries: 4 of 6", weakest result first so the eye lands on what to work on. */
export function skillLines(skills: SkillScore[]): { name: string; score: string; clean: boolean }[] {
  return skills
    .filter((s) => s.total > 0)
    .slice()
    .sort((a, b) => a.right / a.total - b.right / b.total)
    .map((s) => ({ name: s.name, score: `${s.right} of ${s.total}`, clean: s.right === s.total }));
}
