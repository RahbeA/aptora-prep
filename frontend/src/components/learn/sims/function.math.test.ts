import assert from "node:assert/strict";
import { test } from "node:test";
import { feed, fnTest, rule, SECRET, verdict, type FnState } from "./function.math.ts";

const st = (p: Partial<FnState>): FnState => ({ mode: "run", x: 4, a: 2, b: 1, log: [], checked: false, ...p });

test("rules read naturally", () => {
  assert.equal(rule([3, -4]), "f(x) = 3x − 4");
  assert.equal(rule([1, 0]), "f(x) = x");
  assert.equal(rule([-1, 2]), "f(x) = −x + 2");
  assert.equal(rule([0, -5]), "f(x) = −5");
  assert.equal(rule([0, 0]), "f(x) = 0");
});

test("run it: f(4) = 11 and f(0) = 5", () => {
  assert.ok(fnTest({ f: [4, 11] }, st({ a: 2, b: 3 }), SECRET));
  assert.ok(fnTest({ f: [0, 5] }, st({ a: 2, b: 5 }), SECRET));
  assert.ok(!fnTest({ f: [4, 11] }, st({ a: 2, b: 1 }), SECRET));
});

test("crack the rule", () => {
  assert.deepEqual(feed([1, 2], 2), [1, 2]);
  assert.deepEqual(feed([1, 2, 3, 4, 5], 6), [2, 3, 4, 5, 6]);
  const s = st({ mode: "crack", log: [1, 2, 3], a: 3, b: -4 });
  assert.ok(fnTest({ fed: { min: 3 } }, s, SECRET));
  assert.ok(!fnTest({ cracked: true }, s, SECRET));
  assert.ok(fnTest({ cracked: true }, { ...s, checked: true }, SECRET));
  assert.equal(verdict({ ...s, a: 2, b: -2, checked: true }, SECRET), "Not yet. Your rule turns 1 into 0, but the machine gave −1.");
  assert.equal(verdict({ ...s, log: [], a: 1, b: 0, checked: true }, SECRET), "Feed in a few numbers first, then check.");
  assert.equal(verdict({ ...s, log: [2], a: 1, b: 0, checked: true }, SECRET), "It fits so far. Feed in one more number to be sure.");
});
