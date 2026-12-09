import assert from "node:assert/strict";
import { test } from "node:test";
import { inPlace } from "./order.math.ts";

const sorted = (s: Set<number>) => [...s].sort((a, b) => a - b);

test("one moved card is the only one out of place", () => {
  assert.deepEqual(sorted(inPlace([1, 3, 4, 5, 2], [1, 2, 3, 4, 5])), [1, 3, 4, 5]);
});

test("a reversed list never marks the first card as in place", () => {
  assert.deepEqual(sorted(inPlace([5, 4, 3, 2, 1], [1, 2, 3, 4, 5])), [3]);
  assert.deepEqual(sorted(inPlace([4, 3, 2, 1], [1, 2, 3, 4])), []);
});

test("the right order keeps every card", () => {
  assert.deepEqual(sorted(inPlace([1, 2, 3], [1, 2, 3])), [1, 2, 3]);
});
