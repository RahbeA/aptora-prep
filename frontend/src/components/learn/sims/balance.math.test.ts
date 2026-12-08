import assert from "node:assert/strict";
import { test } from "node:test";
import { apply, balanceTest, canApply, divide, divisor, equation, pansOf, PROBLEMS, solution, tilt, type Pans } from "./balance.math.ts";

test("equations and the scale", () => {
  assert.equal(equation(pansOf(PROBLEMS[1])), "3x + 2 = x + 8");
  assert.equal(equation(pansOf(PROBLEMS[2])), "2x − 3 = 5");
  assert.equal(equation([0, 0, 1, -4]), "0 = x − 4");
  assert.equal(equation([0, -4, 1, 0]), "−4 = x");
  assert.deepEqual(PROBLEMS.map(solution), [4, 3, 4]);
  assert.equal(tilt(pansOf(PROBLEMS[1]), 3), 0);
  assert.equal(tilt([2, 2, 1, 8], 3), -3);
});

test("solving 3x + 2 = x + 8 logs each step", () => {
  let s = { v: pansOf(PROBLEMS[1]), log: [] as [string, string][] };
  s = apply(s.v, s.log, 0, -1, 0, 3);
  s = apply(s.v, s.log, 0, 0, -1, 3);
  s = apply(s.v, s.log, 0, 0, -1, 3);
  assert.deepEqual(s.v, [2, 0, 0, 6]);
  assert.deepEqual(s.log, [["2x + 2 = 8", "Take away x"], ["2x = 6", "Take away 2"]]);
  assert.equal(divisor(s.v), 2);
  const d = divide(s.v, s.log);
  assert.deepEqual(d.v, [1, 0, 0, 3]);
  assert.ok(balanceTest({ solved: true, isolated: true }, d.v, 3, 1));
  assert.ok(balanceTest({ isolated: true }, s.v, 3, 1));
  assert.ok(!balanceTest({ solved: true }, s.v, 3, 1));
});

test("one side only tips the scale and isn't logged", () => {
  const s = apply(pansOf(PROBLEMS[1]), [], 1, -1, 0, 3);
  assert.deepEqual(s.v, [2, 2, 1, 8] as Pans);
  assert.deepEqual(s.log, []);
  assert.ok(!canApply([0, 0, 1, 8], 0, -1, 0));
  assert.ok(canApply([0, 0, 1, 8], 2, -1, 0));
});
