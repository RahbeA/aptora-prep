/** Order feedback. Kept apart from the component so it can be unit tested. */

/**
 * Cards counted as in place after a wrong answer: the longest run already in the right relative order, so moving
 * one card shows one card out of place. A "run" of one card says nothing, so then only a card sitting exactly in
 * its own step counts (a fully reversed list marks the middle card at most, never the first).
 */
export function inPlace(order: number[], solution: number[]): Set<number> {
  const pos = order.map((id) => solution.indexOf(id));
  const len = pos.map(() => 1);
  const prev = pos.map(() => -1);
  pos.forEach((p, i) => {
    for (let j = 0; j < i; j++) if (pos[j] < p && len[j] + 1 > len[i]) {
      len[i] = len[j] + 1;
      prev[i] = j;
    }
  });
  const best = Math.max(0, ...len);
  if (best < 2) return new Set(order.filter((id, i) => solution[i] === id));
  const keep = new Set<number>();
  let k = len.indexOf(best);
  while (k >= 0) {
    keep.add(order[k]);
    k = prev[k];
  }
  return keep;
}
