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
  /** `result` is what the server answered (the tools endpoint returns the open unit's tools). */
  saved: (u: U, result: unknown) => void;
  failed: (u: U, timedOut: boolean) => void;
  timeoutMs?: number;
}): ((u: U) => void) & { busy: (key: string) => boolean; dispose: () => void; resume: () => void } {
  const inflight = new Set<string>();
  const waiting = new Map<string, U>();
  // Bumped by dispose: a request started before it never calls back, even after a StrictMode resume.
  let epoch = 0;
  let disposed = false;
  const flush = (u: U) => {
    const k = opts.key(u);
    inflight.add(k);
    const ctl = new AbortController();
    const started = epoch;
    let settled = false;
    const done = (ok: boolean, timedOut = false, result?: unknown) => {
      if (settled) return; // a late answer after the timeout changes nothing
      settled = true;
      clearTimeout(timer);
      inflight.delete(k);
      const report = !disposed && started === epoch;
      if (!ok) {
        waiting.delete(k);
        if (report) opts.failed(u, timedOut);
        return;
      }
      if (report) opts.saved(u, result);
      // Queued edits still go out after the page has gone, so leaving mid-save loses nothing.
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
    opts.send(u, ctl.signal).then((r) => done(true, false, r), () => done(false));
  };
  const save = (u: U) => {
    if (inflight.has(opts.key(u))) waiting.set(opts.key(u), u);
    else flush(u);
  };
  /** The page is going away: open and queued saves still finish (so no edit is lost), but nothing calls back. */
  const dispose = () => {
    disposed = true;
    epoch++;
  };
  /** Mounted again (React StrictMode mounts, unmounts and remounts in development): report new saves again.
   * Saves started before dispose stay silent, so their late results can't show a spurious error. */
  const resume = () => {
    disposed = false;
  };
  return Object.assign(save, { busy: (key: string) => inflight.has(key) || waiting.has(key), dispose, resume });
}

export const RESYNC_DELAY_MS = 2_000;

/**
 * After a save times out, read the server's value for that key once the abandoned request has had time to commit
 * (`delayMs`), and `apply` it only if nothing changed the key meanwhile. `stamp` is the key's change counter: the
 * caller bumps it on every edit and every confirmed save, so a newer change (saving, saved or still waiting) wins
 * even if it finished between the read going out and coming back. Resolves true when it applied the read.
 */
export async function resyncAfterTimeout<T>(opts: {
  stamp: () => number;
  read: () => Promise<T | undefined>;
  apply: (value: T) => void;
  delayMs?: number;
  sleep?: (ms: number) => Promise<void>;
  /** False once the page is gone: then nothing is read or applied. */
  alive?: () => boolean;
}): Promise<boolean> {
  const at = opts.stamp();
  const alive = opts.alive ?? (() => true);
  await (opts.sleep ?? ((ms) => new Promise<void>((r) => setTimeout(r, ms))))(opts.delayMs ?? RESYNC_DELAY_MS);
  if (!alive() || opts.stamp() !== at) return false;
  const value = await opts.read().catch(() => undefined);
  if (value === undefined || !alive() || opts.stamp() !== at) return false;
  opts.apply(value);
  return true;
}

/**
 * What to do when a save fails. A key is "uncertain" after one of its saves timed out (that write may still land)
 * until a save succeeds or a re-read settles it. Rolling back to the last confirmed value is only right when the
 * key is certain; otherwise re-read first, so the screen never shows a value the server no longer has.
 */
export function afterFailedSave(timedOut: boolean, uncertain: boolean): { rollback: boolean; reread: boolean } {
  if (timedOut) return { rollback: true, reread: true };
  return uncertain ? { rollback: false, reread: true } : { rollback: true, reread: false };
}

/**
 * This tab's write order for the server: a random tab id and a counter that only goes up. The server ignores a
 * write only when the same tab already wrote that key with a higher or equal counter; writes from other tabs
 * always apply. No clocks, so a tab with a wrong clock can't lock anyone out, and a reload is simply a new tab.
 */
export function createTabOrder(random: () => string = randomTabId): { tab: string; next: () => number } {
  const tab = random();
  let n = 0;
  return { tab, next: () => ++n };
}

type TabCrypto = { randomUUID?: () => string; getRandomValues?: (a: Uint8Array) => Uint8Array };

/** 32 characters the server accepts ([A-Za-z0-9_-]). randomUUID, then getRandomValues (it also works outside a
 * secure context, where randomUUID is missing), and Math.random only when neither exists. */
export function randomTabId(c: TabCrypto | undefined = (globalThis as { crypto?: TabCrypto }).crypto): string {
  if (c?.randomUUID) return c.randomUUID().replace(/-/g, "");
  if (c?.getRandomValues) return Array.from(c.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, "0")).join("");
  return Array.from({ length: 4 }, () => Math.random().toString(36).slice(2, 10).padEnd(8, "0")).join("");
}
