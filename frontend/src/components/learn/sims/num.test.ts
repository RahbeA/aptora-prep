import assert from "node:assert/strict";
import { test } from "node:test";
import { clean, fmt, matchAll, matchValue, plusMinus, signed, snap, stick } from "./num.ts";

test("fmt never shows -0, NaN or long decimals", () => {
  assert.equal(fmt(-0), "0");
  assert.equal(fmt(-0.0001), "0");
  assert.equal(fmt(NaN), "—");
  assert.equal(fmt(Infinity), "—");
  assert.equal(fmt(1 / 3), "0.33");
  assert.equal(fmt(-2.5), "−2.5");
  assert.equal(fmt(0.1 + 0.2), "0.3");
  assert.equal(signed(3), "+3");
  assert.equal(signed(-3), "−3");
  assert.equal(plusMinus(-4), " − 4");
});

test("snap keeps the step grid clean", () => {
  assert.equal(snap(0.30000000000000004, 0.1, -1, 1), 0.3);
  assert.equal(snap(7, 0.5, -5, 5), 5);
  assert.equal(snap(-1.26, 0.5, -5, 5), -1.5);
  assert.equal(clean(Math.sin(Math.PI)), 0);
});

test("goals match exact values and ranges", () => {
  assert.ok(matchValue(2, 2.0000000001));
  assert.ok(!matchValue(2, 2.1));
  assert.ok(matchValue({ min: 5 }, 5));
  assert.ok(!matchValue({ min: 5 }, 4.9));
  assert.ok(matchValue({ max: 0, min: 0 }, 0));
  assert.ok(matchValue("line", "line"));
  assert.ok(matchAll({ mode: "line", m: 2 }, { mode: "line", m: 2, b: 0 }));
  assert.ok(!matchAll({ nope: 1 }, { m: 1 }));
  assert.ok(matchAll({ through: [0, 2], m: 1 }, { m: 1 }, ["through"]));
  assert.deepEqual(stick([true, false], [false, false]), [true, false]);
});
