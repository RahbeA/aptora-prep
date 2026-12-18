/** Pure helpers for the passage highlighter (testTools.tsx), kept apart so node can test them. */
export type Range3 = [number, number, number]; // [paragraph index, start, end]

/** Merge (or, when every selected character is already highlighted, remove) ranges. */
export function toggleRanges(have: Range3[], add: Range3[]): Range3[] {
  const covered = add.every(([p, s, e]) => {
    const spans = have.filter((h) => h[0] === p).sort((a, b) => a[1] - b[1]);
    let at = s;
    for (const [, hs, he] of spans) {
      if (hs > at) break;
      at = Math.max(at, he);
      if (at >= e) return true;
    }
    return at >= e;
  });
  const byPara = new Map<number, [number, number][]>();
  for (const [p, s, e] of have) byPara.set(p, [...(byPara.get(p) || []), [s, e]]);
  for (const [p, s, e] of add) {
    const spans = byPara.get(p) || [];
    if (covered) {
      byPara.set(p, spans.flatMap(([hs, he]): [number, number][] => {
        if (he <= s || hs >= e) return [[hs, he]];
        return [...(hs < s ? [[hs, s] as [number, number]] : []), ...(he > e ? [[e, he] as [number, number]] : [])];
      }));
    } else {
      const all = [...spans, [s, e] as [number, number]].sort((a, b) => a[0] - b[0]);
      const merged: [number, number][] = [];
      for (const [hs, he] of all) {
        const top = merged[merged.length - 1];
        if (top && hs <= top[1]) top[1] = Math.max(top[1], he);
        else merged.push([hs, he]);
      }
      byPara.set(p, merged);
    }
  }
  return [...byPara.entries()].flatMap(([p, spans]) => spans.filter(([s, e]) => e > s).map(([s, e]) => [p, s, e] as Range3)).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
}

export const SAVE_TIMEOUT_MS = 15_000;

/**
 * Saves tool updates one at a time per key (a question's eliminations, a passage's highlights). Each update
 * carries the key's whole list, so two quick changes sent together could land out of order and the older one
 * would win. Here a change made while that key is saving waits, and only the newest waiting change is sent.
 * `saved` runs for each update the server took; `failed` runs when a save is refused or takes longer than
 * `timeoutMs` (the request is then aborted, so a save that never returns can't block its key), after dropping
 * any change waiting behind it, so the caller can put the screen back to the last saved value. Aborting stops
 * only the browser: a timed-out save may still land on the server, so `failed` gets `timedOut` and the caller
 * should re-read that key from the server (when `busy(key)` is false, so it can't clobber a newer change).
 */
export function createKeyedSaver<U>(opts: {
  key: (u: U) => string;
  send: (u: U, signal: AbortSignal) => Promise<unknown>;
  saved: (u: U) => void;
  failed: (u: U, timedOut: boolean) => void;
  timeoutMs?: number;
}): ((u: U) => void) & { busy: (key: string) => boolean } {
  const inflight = new Set<string>();
  const waiting = new Map<string, U>();
  const flush = (u: U) => {
    const k = opts.key(u);
    inflight.add(k);
    const ctl = new AbortController();
    let settled = false;
    const done = (ok: boolean, timedOut = false) => {
      if (settled) return; // a late answer after the timeout changes nothing
      settled = true;
      clearTimeout(timer);
      inflight.delete(k);
      if (!ok) {
        waiting.delete(k);
        opts.failed(u, timedOut);
        return;
      }
      opts.saved(u);
      const next = waiting.get(k);
      if (next !== undefined) {
        waiting.delete(k);
        flush(next);
      }
    };
    const timer = setTimeout(() => {
      done(false, true);
      ctl.abort();
    }, opts.timeoutMs ?? SAVE_TIMEOUT_MS);
    opts.send(u, ctl.signal).then(() => done(true), () => done(false));
  };
  const save = (u: U) => {
    if (inflight.has(opts.key(u))) waiting.set(opts.key(u), u);
    else flush(u);
  };
  return Object.assign(save, { busy: (key: string) => inflight.has(key) || waiting.has(key) });
}
