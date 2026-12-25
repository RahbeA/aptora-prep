// The personal lead line on the ACT diagnostic results page. Real values only: anything missing is left out.

/** Whole days from today to a YYYY-MM-DD date, or null when it is missing, unreadable, today or past. */
export function daysUntil(iso: string | null | undefined, now = new Date()): number | null {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso || "");
  if (!m) return null;
  const days = Math.round((Date.UTC(+m[1], +m[2] - 1, +m[3]) - Date.UTC(now.getFullYear(), now.getMonth(), now.getDate())) / 86_400_000);
  return days > 0 ? days : null;
}

/** The personal lead under the score, from real values only. A missing goal or test date is left out. */
export function goalLine(goal: number | null | undefined, days: number | null): string {
  const g = typeof goal === "number" && goal >= 1 && goal <= 36 ? `Your goal is ${goal}` : "";
  const d = days ? `your test is in ${days} ${days === 1 ? "day" : "days"}` : "";
  const lead = g && d ? `${g}, and ${d}. ` : g ? `${g}. ` : d ? `Y${d.slice(1)}. ` : "";
  return `${lead}Here's where your points are.`;
}
