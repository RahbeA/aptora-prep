import assert from "node:assert/strict";
import { test } from "node:test";
import { goalLine, skillLines } from "./practiceSummary.ts";

test("goal line reports minutes added and progress against the student's goal", () => {
  assert.equal(goalLine({ added_minutes: 4, today_minutes: 12, goal_minutes: 30 }), "+4 min toward today's goal. 12 of 30 min so far today.");
});

test("goal line says the goal is done once today's minutes reach it", () => {
  assert.equal(goalLine({ added_minutes: 6, today_minutes: 31, goal_minutes: 30 }), "+6 min toward today's goal. Today's 30 min goal is done.");
});

test("goal line never claims minutes for a set that took under a minute", () => {
  assert.equal(goalLine({ added_minutes: 0, today_minutes: 0, goal_minutes: 30 }), "0 of 30 min so far today.");
});

test("skill lines read 'right of total', weakest first, and skip skills with nothing answered", () => {
  const rows = skillLines([
    { name: "Possessives", right: 2, total: 2 },
    { name: "Sentence boundaries", right: 4, total: 6 },
    { name: "Concision", right: 0, total: 0 },
  ]);
  assert.deepEqual(rows, [
    { name: "Sentence boundaries", score: "4 of 6", clean: false },
    { name: "Possessives", score: "2 of 2", clean: true },
  ]);
});
