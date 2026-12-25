import assert from "node:assert/strict";
import { test } from "node:test";
import { afterHero, inProgress, pickCta } from "./homePlan.ts";

const a = { title: "Finish: Locating and understanding details", to: "/app/lessons/a" };
const b = { title: "Practice: Mean, median and mode", to: "/app/practice" };

test("a lesson the student already opened is continued, not started", () => {
  assert.equal(pickCta({ kind: "lesson", ...a }, "Start lesson"), "Continue lesson");
  assert.equal(pickCta({ kind: "strategy", title: "Finish: Pacing" }, "Start lesson"), "Continue lesson");
  assert.equal(pickCta({ kind: "lesson", title: "Lesson: Commas" }, "Start lesson"), "Start lesson");
  assert.equal(inProgress({ kind: "practice", title: "Finish: odd" }), false);
});

test("the hero's item is not repeated as the plan's first row", () => {
  assert.deepEqual(afterHero([a, b], a), { rows: [b], led: true });
  // The hero shows the title without its "Lesson: " prefix.
  assert.deepEqual(afterHero([{ title: "Lesson: Commas", to: "/app/lessons/c" }, b], { title: "Commas", to: "/app/lessons/c" }), { rows: [b], led: true });
  assert.deepEqual(afterHero([a], a), { rows: [], led: true });
});

test("a plan that starts with something else is left whole", () => {
  assert.deepEqual(afterHero([b, a], a), { rows: [b, a], led: false });
  assert.deepEqual(afterHero([{ title: "Practice: Commas", to: "/app/practice" }], b), { rows: [{ title: "Practice: Commas", to: "/app/practice" }], led: false });
  assert.deepEqual(afterHero([], a), { rows: [], led: false });
});
