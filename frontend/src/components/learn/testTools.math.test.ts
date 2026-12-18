import assert from "node:assert/strict";
import { test } from "node:test";
import { toggleRanges, type Range3 } from "./testTools.math.ts";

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
