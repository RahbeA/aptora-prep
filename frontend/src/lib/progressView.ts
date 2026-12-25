/** Small pure decisions behind the Progress, Achievements, Games and Kart Race screens, kept here so they can be unit tested. */
// Structural types only: importing lib/progress would pull the API client into the node unit tests.
type Badge = { name: string; desc: string; earned: string | null; current: number; total: number };
type Subject = "math" | "english" | null;

/** With nothing earned yet: name the badge the student is closest to, from the real counts, or how the quickest ones are earned. */
export function firstBadgeHint(a: { groups: { items: Badge[] }[] }): string {
  const open = a.groups.flatMap((g) => g.items).filter((it) => !it.earned && it.current > 0 && it.total > 0);
  const near = open.sort((x, y) => y.current / y.total - x.current / x.total)[0];
  return near ? `Closest: ${near.name}, ${near.current} of ${near.total}. ${near.desc}.`
    : "The quickest ones: reach Familiar on a skill, take a diagnostic or study 3 days in a row.";
}

/** Pacing checks only start at 10 timed answers in a section (MIN_TIMED in backend/knowledge/behavior.py). */
export const HABIT_MIN_ANSWERS = 10;

/** Test habits shows when something is flagged, or when there are enough timed answers for "nothing flagged" to mean something. */
export function showHabits(flagged: number, sections: Record<string, { items: number }>): boolean {
  return flagged > 0 || Object.values(sections).some((s) => s.items >= HABIT_MIN_ANSWERS);
}

/** The cards under the daily challenge: the student's weaker subject first (same order within each group), and
 *  under "All" without today's daily game, which already has the big card above. */
export function orderGames<G extends { slug: string; category: string; subject?: Subject }>(d: { games: G[]; daily: string; focus?: Subject }, cat: string): G[] {
  const list = d.games.filter((g) => (cat === "All" ? g.slug !== d.daily : g.category === cat));
  return d.focus ? [...list.filter((g) => g.subject === d.focus), ...list.filter((g) => g.subject !== d.focus)] : list;
}

/** A gap on the track, at least 1: "1 meter", "12 meters". */
export function meters(gap: number): string {
  const m = Math.max(1, Math.round(gap));
  return `${m} meter${m === 1 ? "" : "s"}`;
}
