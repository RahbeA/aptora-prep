import assert from "node:assert/strict";
import { test } from "node:test";
import { looksMath, splitQuote } from "./worked.text.ts";

test("equations and arithmetic are math", () => {
  for (const t of ["2x + 3 = 11", "x = 4", "3(x − 2) = 12", "12 ÷ 4 = 3", "slope = (5 − 1) / (3 − 1) = 2", "7 * 8"]) assert.equal(looksMath(t), true, t);
});

test("sentences are prose, even with a number or a dash in them", () => {
  for (const t of [
    "Covers the contest, the logbook and the scientists. Keep it.",
    "One detail from sentence 3. Too narrow.",
    "P1: neighbors who barely knew each other crowd into one kitchen. P2: they share and have fun.",
    "The subject is plural, so the verb = plural too, and that means we keep the original wording.",
    "A", "",
  ]) assert.equal(looksMath(t), false, t);
});

test("splits passage, question and inline choices", () => {
  const q = "Line one of the passage.\n\nSecond paragraph.\nWhich choice best states the main idea of the text?\nA. First one.  B. Second one.  C. Third, with a comma.  D. Fourth one.";
  assert.deepEqual(splitQuote(q), {
    passage: "Line one of the passage.\n\nSecond paragraph.",
    question: "Which choice best states the main idea of the text?",
    choices: [{ letter: "A", text: "First one." }, { letter: "B", text: "Second one." }, { letter: "C", text: "Third, with a comma." }, { letter: "D", text: "Fourth one." }],
  });
});

test("splits choices written one per line with brackets", () => {
  const q = "A passage here.\n\nBased on the passage, what can most reasonably be inferred?\nA) One.\nB) Two.\nC) Three.\nD) Four.";
  const p = splitQuote(q);
  assert.equal(p?.passage, "A passage here.");
  assert.equal(p?.question, "Based on the passage, what can most reasonably be inferred?");
  assert.deepEqual(p?.choices.map((c) => c.text), ["One.", "Two.", "Three.", "Four."]);
});

test("leaves anything else alone", () => {
  assert.equal(splitQuote("Just a passage with no question."), null);
  assert.equal(splitQuote("Passage.\nWhich one?\nA. One.  B. Two.  C. Three."), null); // no D
  assert.equal(splitQuote("Which one?\nA. One.  B. Two.  C. Three.  D. Four."), null); // no passage
  assert.equal(splitQuote("Passage.\nNot a question\nA. One.  B. Two.  C. Three.  D. Four."), null);
  assert.equal(splitQuote("Passage. A. B. Carter said so. C. D. Four."), null);
});
