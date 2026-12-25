import assert from "node:assert/strict";
import { test } from "node:test";
import { keyResponse } from "./keyResponse.ts";

test("multiple choice sends the marked choice", () => {
  assert.deepEqual(keyResponse({ kind: "mcq", answer: 2, solution: null }), { choice: 2 });
  assert.equal(keyResponse({ kind: "mcq", answer: null, solution: null }), null);
});

test("typed answers have no key in the reveal, so they keep Retry", () => {
  assert.equal(keyResponse({ kind: "spr", answer: null, solution: null }), null);
});

test("structured kinds map their solution to a response", () => {
  assert.deepEqual(keyResponse({ kind: "spot_mistake", answer: null, solution: { wrong_step: 1, fix: "x" } }), { step: 1 });
  assert.deepEqual(keyResponse({ kind: "highlight", answer: null, solution: { sentences: [3, 4] } }), { sentence: 3 });
  assert.deepEqual(keyResponse({ kind: "tap_fix", answer: null, solution: { segment: 1, option: 0 } }), { segment: 1, option: 0 });
  assert.deepEqual(keyResponse({ kind: "order", answer: null, solution: { order: ["a", "b"] } }), { order: ["a", "b"] });
});

test("unknown kinds and broken solutions give nothing", () => {
  assert.equal(keyResponse({ kind: "new_kind", answer: null, solution: { x: 1 } }), null);
  assert.equal(keyResponse({ kind: "highlight", answer: null, solution: { sentences: [] } }), null);
  assert.equal(keyResponse({ kind: "order", answer: null, solution: null }), null);
});
