import assert from "node:assert/strict";
import { test } from "node:test";
import { miniAction } from "./miniAction.ts";

test("before an answer the button checks it", () => {
  assert.equal(miniAction(null, false, false), "check");
});

test("a miss with the right answer shown offers Got it, not Try again", () => {
  assert.equal(miniAction({ correct: false }, true, false), "got_it");
});

test("after Got it, or a correct answer, there is nothing left to tap", () => {
  assert.equal(miniAction({ correct: false }, true, true), "none");
  assert.equal(miniAction({ correct: true }, true, false), "none");
});

test("typed answers, whose reveal can't mark the answer, keep Try again", () => {
  assert.equal(miniAction({ correct: false }, false, false), "retry");
});
