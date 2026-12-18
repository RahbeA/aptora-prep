import assert from "node:assert/strict";
import { test } from "node:test";
import { createKeyedSaver, toggleRanges, type Range3 } from "./testTools.math.ts";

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
    send: (u) => new Promise<void>((resolve, reject) => calls.push({ u, resolve, reject: () => reject(new Error("no")) })),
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
