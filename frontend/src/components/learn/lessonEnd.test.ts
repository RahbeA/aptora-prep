import assert from "node:assert/strict";
import { test } from "node:test";
import { completeLead, LEVEL_NOTE, startStep, stepLabel } from "./lessonEnd.ts";

const idea = { kind: "idea", label: "Big idea" };
const taken = { kind: "mastery", label: "Mastery check", last: { passed: false } };
const untaken = { kind: "mastery", label: "Mastery check", last: null };
const cards = { kind: "cards", label: "Flashcards" };

test("a plain-text step labelled Trap spotlight reads Start here; real trap steps keep their label", () => {
  assert.equal(stepLabel({ kind: "idea", label: "Trap spotlight" }), "Start here");
  assert.equal(stepLabel({ kind: "trap", label: "Trap spotlight" }), "Trap spotlight");
  assert.equal(stepLabel(idea), "Big idea");
});

test("the player resumes at the saved step, or at the start of a finished lesson", () => {
  assert.equal(startStep([idea, taken, cards], 1, false, false), 1);
  assert.equal(startStep([idea, taken, cards], 9, false, false), 2);
  assert.equal(startStep([idea, taken, cards], 2, true, false), 0);
});

test("back from a finished mastery check, the lesson carries on at the next step", () => {
  assert.equal(startStep([idea, taken, cards], 1, false, true), 2);
  // The check is the last step: stay on it, where Finish lesson is.
  assert.equal(startStep([idea, taken], 1, false, true), 1);
  // Never started the check (or the link was typed by hand): no skipping.
  assert.equal(startStep([idea, untaken, cards], 1, false, true), 1);
  assert.equal(startStep([idea, taken, cards], 0, false, true), 0);
  // Lesson already finished: straight to the Complete screen, which shows the result.
  assert.equal(startStep([idea, taken, cards], 1, true, true), 3);
});

test("the Complete screen leads with a skipped mastery check", () => {
  assert.equal(completeLead({ hasCheck: true, checkTaken: false, pickKind: "lesson", hasNext: true }), "check");
  assert.equal(completeLead({ hasCheck: true, checkTaken: true, pickKind: "lesson", hasNext: true }), "pick");
});

test("a diagnostic pick never outranks the next lesson", () => {
  assert.equal(completeLead({ hasCheck: false, checkTaken: false, pickKind: "diagnostic", hasNext: true }), "next");
  assert.equal(completeLead({ hasCheck: false, checkTaken: false, pickKind: "diagnostic", hasNext: false }), "pick");
  assert.equal(completeLead({ hasCheck: false, checkTaken: false, pickKind: null, hasNext: true }), "next");
  assert.equal(completeLead({ hasCheck: false, checkTaken: false, pickKind: null, hasNext: false }), "path");
});

test("level notes are plain and have no em dashes", () => {
  for (const k of ["Familiar", "Proficient", "Mastered"]) assert.ok(LEVEL_NOTE[k] && !LEVEL_NOTE[k].includes("—"));
});
