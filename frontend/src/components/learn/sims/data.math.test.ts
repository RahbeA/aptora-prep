import assert from "node:assert/strict";
import { test } from "node:test";
import { dataTest, mean, median, setValue } from "./data.math.ts";

test("mean and median", () => {
  assert.equal(mean([70, 78, 80, 86, 91]), 81);
  assert.equal(median([91, 70, 86, 78, 80]), 80);
  assert.equal(median([1, 2, 3, 4]), 2.5);
  assert.equal(mean([]), 0);
});

test("values stay whole numbers from 0 to 100", () => {
  assert.deepEqual(setValue([1, 2, 3], 1, 150), [1, 100, 3]);
  assert.deepEqual(setValue([1, 2, 3], 1, -4.6), [1, 0, 3]);
  assert.deepEqual(setValue([1, 2, 3], 1, NaN), [1, 2, 3]);
});

test("goals: pull the mean below the median, make them equal", () => {
  assert.ok(dataTest({ gap: { min: 5 } }, [10, 78, 80, 86, 91], "bar"));
  assert.ok(!dataTest({ gap: { min: 5 } }, [70, 78, 80, 86, 91], "bar"));
  assert.ok(dataTest({ gap: 0 }, [65, 78, 80, 86, 91], "bar"));
  assert.ok(dataTest({ mode: "scatter" }, [65, 78, 80, 86, 91], "scatter"));
});
