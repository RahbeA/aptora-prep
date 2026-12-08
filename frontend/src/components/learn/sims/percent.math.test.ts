import assert from "node:assert/strict";
import { test } from "node:test";
import { asFraction, money, PERCENT_START, percentTest, prices, sentence, type PercentState } from "./percent.math.ts";

const st = (p: Partial<PercentState>): PercentState => ({ ...PERCENT_START, ...p });

test("percent of a number", () => {
  assert.equal(sentence(st({ p: 15, whole: 60 })).eq, "15% of 60 = 9");
  assert.equal(asFraction(25), "25% = 0.25 = 1/4");
  assert.equal(asFraction(0), "0% = 0 = 0/1");
  assert.ok(percentTest({ p: 15, whole: 60, part: 9 }, st({ p: 15, whole: 60 })));
});

test("up 20% then down 20% isn't a round trip; undoing a 25% rise is 20% off", () => {
  assert.deepEqual(prices(st({ up: 20, down: -20 })), [100, 120, 96]);
  assert.equal(sentence(st({ mode: "change", up: 20, down: -20 })).note, "Overall, that's 4% lower than where it started.");
  assert.ok(percentTest({ up: 25, final: 100 }, st({ up: 25, down: -20 })));
  assert.equal(sentence(st({ mode: "change", up: 25, down: -20 })).note, "Back to exactly $100.");
  assert.equal(money(96.8), "$96.80");
  assert.equal(money(110), "$110");
});

test("ratios split a total into blocks", () => {
  assert.equal(sentence(st({ mode: "ratio", blue: 3, yellow: 5, total: 40 })).note, "40 ÷ 8 blocks = 5 per block");
  assert.equal(sentence(st({ mode: "ratio", blue: 1, yellow: 2, total: 10 })).note, "10 ÷ 3 blocks = 3.33 per block");
  assert.ok(percentTest({ blue: 3, yellow: 5, total: 40 }, st({ mode: "ratio", blue: 3, yellow: 5, total: 40 })));
});
