import assert from "node:assert/strict";
import { test } from "node:test";
import { afterFailedSave, createKeyedSaver, createTabOrder, randomTabId, resyncAfterTimeout, toggleRanges, type Range3 } from "./testTools.math.ts";

test("new highlights merge with overlapping ones in the same paragraph", () => {
  assert.deepEqual(toggleRanges([[0, 0, 5], [1, 3, 8]], [[0, 4, 10]]), [[0, 0, 10], [1, 3, 8]]);
  assert.deepEqual(toggleRanges([], [[2, 5, 9], [3, 0, 4]]), [[2, 5, 9], [3, 0, 4]]);
});

test("selecting text that is all highlighted removes just that part", () => {
  const have: Range3[] = [[0, 0, 20]];
  assert.deepEqual(toggleRanges(have, [[0, 5, 10]]), [[0, 0, 5], [0, 10, 20]]);
  assert.deepEqual(toggleRanges(have, [[0, 0, 20]]), []);
});

test("a selection that is only partly highlighted adds instead of removing", () => {
  assert.deepEqual(toggleRanges([[0, 0, 5]], [[0, 3, 9]]), [[0, 0, 9]]);
  // Touching spans are joined, and a removal across two adjacent spans works.
  assert.deepEqual(toggleRanges([[0, 0, 5], [0, 5, 9]], [[0, 2, 7]]), [[0, 0, 2], [0, 7, 9]]);
});

type Up = { q: number; choices: number[] };
function harness() {
  const calls: { u: Up; resolve: () => void; reject: () => void }[] = [];
  const saved: Up[] = [];
  const failed: Up[] = [];
  const save = createKeyedSaver<Up>({
    key: (u) => String(u.q),
    send: (u: Up) => new Promise<void>((resolve, reject) => calls.push({ u, resolve, reject: () => reject(new Error("no")) })),
    saved: (u) => saved.push(u),
    failed: (u) => failed.push(u),
  });
  return { calls, saved, failed, save };
}
const tick = () => new Promise((r) => setTimeout(r, 0));

test("quick changes to one question save one at a time, and the newest wins", async () => {
  const h = harness();
  h.save({ q: 1, choices: [0] });
  h.save({ q: 1, choices: [0, 1] });
  h.save({ q: 1, choices: [0, 1, 2] });
  assert.equal(h.calls.length, 1); // the others wait for the first
  h.calls[0].resolve();
  await tick();
  assert.deepEqual(h.calls.map((c) => c.u.choices), [[0], [0, 1, 2]]); // the middle one is skipped
  h.calls[1].resolve();
  await tick();
  assert.deepEqual(h.saved.map((u) => u.choices), [[0], [0, 1, 2]]);
});

test("different questions save side by side", () => {
  const h = harness();
  h.save({ q: 1, choices: [0] });
  h.save({ q: 2, choices: [3] });
  assert.equal(h.calls.length, 2);
});

test("a save that never returns times out, aborts its request, rolls back and frees the question", async () => {
  const signals: AbortSignal[] = [];
  const failed: Up[] = [];
  const timeouts: boolean[] = [];
  const saved: Up[] = [];
  let sends = 0;
  const save = createKeyedSaver<Up>({
    key: (u) => String(u.q),
    send: (_u, signal) => {
      sends++;
      signals.push(signal);
      return sends === 1 ? new Promise<void>(() => {}) : Promise.resolve(); // the first one hangs
    },
    saved: (u) => saved.push(u),
    failed: (u, timedOut) => {
      failed.push(u);
      timeouts.push(timedOut);
    },
    timeoutMs: 20,
  });
  save({ q: 1, choices: [0] });
  save({ q: 1, choices: [0, 1] }); // waits behind the hung save
  assert.equal(save.busy("1"), true);
  await new Promise((r) => setTimeout(r, 40));
  assert.deepEqual(failed.map((u) => u.choices), [[0]]);
  assert.deepEqual(timeouts, [true]); // so the caller re-reads the server's value
  assert.equal(save.busy("1"), false);
  assert.equal(signals[0].aborted, true);
  assert.equal(sends, 1); // the waiting change was dropped with it
  save({ q: 1, choices: [2] });
  await tick();
  assert.deepEqual(saved.map((u) => u.choices), [[2]]);
});

test("a refused save is reported and drops the change waiting behind it", async () => {
  const h = harness();
  h.save({ q: 1, choices: [0] });
  h.save({ q: 1, choices: [0, 1] });
  h.calls[0].reject();
  await tick();
  assert.deepEqual(h.failed.map((u) => u.choices), [[0]]);
  assert.equal(h.calls.length, 1);
  h.save({ q: 1, choices: [2] }); // the next change sends at once
  assert.equal(h.calls.length, 2);
});

test("a successful save hands its server answer to saved", async () => {
  const got: unknown[] = [];
  const save = createKeyedSaver<Up>({
    key: (u) => String(u.q),
    send: () => Promise.resolve({ tools: { eliminated: { "1": [3] }, highlights: {} } }),
    saved: (_u, result) => got.push(result),
    failed: () => {},
  });
  save({ q: 1, choices: [3] });
  await tick();
  assert.deepEqual(got, [{ tools: { eliminated: { "1": [3] }, highlights: {} } }]);
});

function resyncHarness() {
  let stamp = 0;
  let wake: () => void = () => {};
  let answer: (v: string | undefined) => void = () => {};
  let reads = 0;
  const applied: string[] = [];
  const run = resyncAfterTimeout<string>({
    stamp: () => stamp,
    sleep: () => new Promise<void>((r) => (wake = r)),
    read: () => {
      reads++;
      return new Promise((r) => (answer = r));
    },
    apply: (v) => applied.push(v),
  });
  return { run, applied, reads: () => reads, bump: () => stamp++, wake: () => wake(), answer: (v?: string) => answer(v) };
}

test("the re-read waits first, then applies the server's value", async () => {
  const h = resyncHarness();
  await tick();
  assert.equal(h.reads(), 0); // nothing read before the abandoned save has had time to commit
  h.wake();
  await tick();
  assert.equal(h.reads(), 1);
  h.answer("server");
  assert.equal(await h.run, true);
  assert.deepEqual(h.applied, ["server"]);
});

test("a change during the wait cancels the re-read", async () => {
  const h = resyncHarness();
  h.bump();
  h.wake();
  assert.equal(await h.run, false);
  assert.equal(h.reads(), 0);
});

test("a newer change that saved while the read was out wins over the read", async () => {
  const h = resyncHarness();
  h.wake();
  await tick();
  h.bump(); // a newer change was made and saved after the GET went out
  h.answer("stale");
  assert.equal(await h.run, false);
  assert.deepEqual(h.applied, []);
});

test("a failed re-read applies nothing", async () => {
  const h = resyncHarness();
  h.wake();
  await tick();
  h.answer(undefined);
  assert.equal(await h.run, false);
});

test("leaving the page mid-save: open and queued saves still finish, but nothing calls back", async () => {
  const calls: { u: Up; signal: AbortSignal; resolve: () => void }[] = [];
  const reported: string[] = [];
  const save = createKeyedSaver<Up>({
    key: (u) => String(u.q),
    send: (u, signal) => new Promise<void>((resolve) => calls.push({ u, signal, resolve })),
    saved: (u) => reported.push(`saved ${u.choices}`),
    failed: (u) => reported.push(`failed ${u.choices}`),
  });
  save({ q: 1, choices: [0] });
  save({ q: 1, choices: [0, 1] }); // queued behind the first
  save.dispose();
  assert.equal(calls[0].signal.aborted, false); // not aborted
  calls[0].resolve();
  await tick();
  assert.deepEqual(calls.map((c) => c.u.choices), [[0], [0, 1]]); // the queued edit still went out
  calls[1].resolve();
  await tick();
  assert.deepEqual(reported, []);
});

test("after a StrictMode resume, saves from before dispose stay silent and new ones report", async () => {
  const pending: { u: Up; reject: () => void; resolve: () => void }[] = [];
  const reported: string[] = [];
  const save = createKeyedSaver<Up>({
    key: (u) => String(u.q),
    send: (u) => new Promise<void>((resolve, reject) => pending.push({ u, resolve, reject: () => reject(new Error("aborted")) })),
    saved: (u) => reported.push(`saved ${u.q}`),
    failed: (u) => reported.push(`failed ${u.q}`),
  });
  save({ q: 1, choices: [0] });
  save.dispose();
  save.resume();
  pending[0].reject(); // a rejection that arrives after the remount
  save({ q: 2, choices: [0] });
  pending[1].resolve();
  await tick();
  assert.deepEqual(reported, ["saved 2"]); // no spurious "didn't save" for question 1
});

test("a re-read stops if the page goes away during the wait or the read", async () => {
  for (const when of ["wait", "read"] as const) {
    let alive = true;
    let reads = 0;
    const applied: string[] = [];
    const run = resyncAfterTimeout<string>({
      stamp: () => 0,
      alive: () => alive,
      sleep: async () => {
        if (when === "wait") alive = false;
      },
      read: async () => {
        reads++;
        if (when === "read") alive = false;
        return "server";
      },
      apply: (v) => applied.push(v),
    });
    assert.equal(await run, false);
    assert.equal(reads, when === "wait" ? 0 : 1);
    assert.deepEqual(applied, []);
  }
});

test("a refused save on a key whose earlier save timed out re-reads instead of rolling back", () => {
  assert.deepEqual(afterFailedSave(true, false), { rollback: true, reread: true });
  assert.deepEqual(afterFailedSave(true, true), { rollback: true, reread: true });
  assert.deepEqual(afterFailedSave(false, true), { rollback: false, reread: true });
  assert.deepEqual(afterFailedSave(false, false), { rollback: true, reread: false });
});

test("a tab's order is a random id and a counter that only goes up, with no clock", () => {
  const a = createTabOrder(() => "tab-aaaaaaaa");
  assert.equal(a.tab, "tab-aaaaaaaa");
  assert.deepEqual([a.next(), a.next(), a.next()], [1, 2, 3]);
  const b = createTabOrder();
  const c = createTabOrder();
  assert.match(b.tab, /^[A-Za-z0-9_-]{8,64}$/); // what the server accepts
  assert.notEqual(b.tab, c.tab); // each tab (and each reload) is its own
  assert.equal(b.next(), 1);
});

test("a tab id comes from randomUUID, then getRandomValues, and Math.random only without either", () => {
  const ok = /^[A-Za-z0-9_-]{8,64}$/;
  assert.equal(randomTabId({ randomUUID: () => "12345678-aaaa-bbbb-cccc-1234567890ab" }), "12345678aaaabbbbcccc1234567890ab");
  let filled = 0;
  const bytes = randomTabId({
    getRandomValues: (a) => {
      filled++;
      a.forEach((_, k) => (a[k] = k * 17));
      return a;
    },
  });
  assert.equal(filled, 1);
  assert.equal(bytes, Array.from({ length: 16 }, (_, k) => (k * 17).toString(16).padStart(2, "0")).join(""));
  assert.match(bytes, ok);
  const real = Math.random;
  let calls = 0;
  Math.random = () => (calls++, 0.5);
  try {
    randomTabId({ getRandomValues: (a) => a });
    assert.equal(calls, 0); // getRandomValues was enough
    assert.match(randomTabId({}), ok);
    assert.ok(calls > 0);
  } finally {
    Math.random = real;
  }
});
