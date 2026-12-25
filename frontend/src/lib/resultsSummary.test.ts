import assert from "node:assert/strict";
import { test } from "node:test";
import { daysUntil, goalLine } from "./resultsSummary.ts";

const now = new Date(2026, 11, 25, 23, 30);

test("daysUntil counts whole calendar days and ignores the time of day", () => {
  assert.equal(daysUntil("2027-04-10", now), 106);
  assert.equal(daysUntil("2026-12-26", now), 1);
});

test("daysUntil is null for a missing, unreadable, same-day or past date", () => {
  for (const v of [null, undefined, "", "soon", "2026-12-25", "2026-06-01"]) assert.equal(daysUntil(v, now), null);
});

test("goalLine uses only the values it has", () => {
  assert.equal(goalLine(27, 106), "Your goal is 27, and your test is in 106 days. Here's where your points are.");
  assert.equal(goalLine(27, null), "Your goal is 27. Here's where your points are.");
  assert.equal(goalLine(null, 1), "Your test is in 1 day. Here's where your points are.");
  assert.equal(goalLine(null, null), "Here's where your points are.");
});

test("goalLine drops a goal that is not on the ACT scale", () => {
  assert.equal(goalLine(1400, null), "Here's where your points are.");
  assert.equal(goalLine(0, 30), "Your test is in 30 days. Here's where your points are.");
});

test("goalLine does not point at a gap when the estimate already meets the goal", () => {
  assert.equal(goalLine(27, 106, 30), "That's at or above your goal of 27, and your test is in 106 days. Let's lock it in.");
  assert.equal(goalLine(27, null, 27), "That's at or above your goal of 27. Let's lock it in.");
  assert.equal(goalLine(31, null, 30), "Your goal is 31. Here's where your points are.");
  assert.equal(goalLine(27, null, null), "Your goal is 27. Here's where your points are.");
  assert.equal(goalLine(1400, 5, 30), "Your test is in 5 days. Here's where your points are.");
});
