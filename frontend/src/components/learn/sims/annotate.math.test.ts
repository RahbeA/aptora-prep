import assert from "node:assert/strict";
import { test } from "node:test";
import { annotateTest, PASSAGE, score, toggle, type Marks } from "./annotate.math.ts";

const right: Marks = { 0: "claim", 1: "evidence", 2: "transition", 3: "evidence", 4: "transition", 6: "transition", 7: "evidence" };

test("marks toggle and score", () => {
  assert.deepEqual(toggle({}, 0, "claim"), { 0: "claim" });
  assert.deepEqual(toggle({ 0: "claim" }, 0, "claim"), {});
  assert.deepEqual(toggle({ 0: "claim" }, 0, "evidence"), { 0: "evidence" });
  const s = score(PASSAGE, { ...right, 5: "evidence" });
  assert.deepEqual(s.wrong, [5]);
  assert.equal(s.left, 0);
  assert.ok(score(PASSAGE, right).all);
});

test("goals wait for the check", () => {
  assert.ok(!annotateTest({ claim: true }, PASSAGE, right, false));
  assert.ok(annotateTest({ claim: true }, PASSAGE, right, true));
  assert.ok(annotateTest({ all: true }, PASSAGE, right, true));
  assert.ok(!annotateTest({ all: true }, PASSAGE, { ...right, 5: "evidence" }, true));
  assert.ok(!annotateTest({ evidence: true }, PASSAGE, { 0: "claim" }, true));
});
