import assert from "node:assert/strict";
import { test } from "node:test";
import { soonLine } from "./video.soon.ts";

test("a video that isn't ready says so in one short line, with no minutes", () => {
  for (const line of [soonLine({ questions: [] }, true), soonLine({ questions: [] }, false), soonLine({ steps: ["a"], questions: [] }, true), soonLine({ questions: [{}] }, false)]) {
    assert.ok(line.startsWith("Video coming soon."));
    assert.doesNotMatch(line, /\bmin\b|\d/i);
    assert.ok(!line.includes("\u2014"));
    assert.ok(line.length < 80);
  }
});

test("it points at the rest of the lesson only when there is one", () => {
  assert.equal(soonLine({ questions: [] }, true), "Video coming soon. Keep going: the other steps in this lesson cover it.");
  assert.equal(soonLine({ questions: [] }, false), "Video coming soon.");
});

test("it points at the step's own key points or practice when it has them", () => {
  assert.match(soonLine({ steps: ["Find the slope"], questions: [] }, true), /key points/);
  assert.match(soonLine({ questions: [{}] }, true), /practice below/);
});
