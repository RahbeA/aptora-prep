import assert from "node:assert/strict";
import { test } from "node:test";
import { read, sentenceTest, swap, usedUp, words, type Token } from "./sentence.math.ts";

const t = (s: string) => s.split(" ") as Token[];

test("says complete, fragment, run-on or comma splice", () => {
  assert.equal(read([]).verdict, "empty");
  assert.equal(read(t("A")).verdict, "complete");
  assert.equal(read(t("S A")).verdict, "fragment");
  assert.equal(read(t("A , B")).verdict, "comma_splice");
  assert.equal(read(t("A B")).verdict, "run_on");
  assert.equal(read(t("A c B")).verdict, "almost");
  assert.equal(read(t("A , c B .")).pattern, "comma_conjunction");
  assert.equal(read(t("S A , B")).pattern, "dependent_first");
  assert.equal(read(t("A S B")).pattern, "dependent_last");
  assert.equal(read(t("A ; B")).pattern, "semicolon");
  assert.equal(read(t(", ;")).verdict, "building");
});

test("goals and tiles", () => {
  assert.ok(sentenceTest({ verdict: "complete" }, t("A ; B")));
  assert.ok(sentenceTest({ pattern: "dependent_first" }, t("S A , B .")));
  assert.ok(!sentenceTest({ pattern: "dependent_first" }, t("A S B")));
  assert.deepEqual(words(t("S A , B")), ["After", "the rain stopped", ",", "we finished the game"]);
  assert.deepEqual(words(t("A . B")), ["The rain stopped", ".", "We finished the game"]);
  assert.ok(usedUp(t("A"), "A"));
  assert.ok(!usedUp(t(","), ","));
  assert.deepEqual(swap(t("A B"), 0, 1), t("B A"));
  assert.deepEqual(swap(t("A B"), 1, 1), t("A B"));
});
