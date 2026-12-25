// Small rules for the home hub's hero and plan list. Pure, so they can be unit tested.

const PREFIX = /^(Lesson|Practice|Watch|Strategy): /;

/** The recommender titles a lesson the student already opened "Finish: ...". The pick carries no other
 *  in-progress flag, so the title is the signal. */
export const inProgress = (p: { kind: string; title: string }) => (p.kind === "lesson" || p.kind === "strategy") && p.title.startsWith("Finish: ");

/** The hero button's words: a lesson already opened is continued, not started. */
export const pickCta = (p: { kind: string; title: string }, fallback: string) => (inProgress(p) ? "Continue lesson" : fallback);

/** The plan rows left once the hero has shown its item: when row 1 is the hero's item it is dropped, so the
 *  item is on the page once. `led` says whether that happened. */
export function afterHero<T extends { title: string; to: string }>(rows: T[], hero: { title: string; to: string }): { rows: T[]; led: boolean } {
  const first = rows[0];
  const led = !!first && first.to === hero.to && first.title.replace(PREFIX, "") === hero.title.replace(PREFIX, "");
  return { rows: led ? rows.slice(1) : rows, led };
}
