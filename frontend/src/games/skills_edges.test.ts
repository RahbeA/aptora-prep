import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { bankSkill, linearSkill, MAX_RESULTS, SKILL, SKILL_UNIT, SkillLog } from "./skills.ts";

const repo = (path: string) => readFileSync(new URL(`../../../${path}`, import.meta.url), "utf8");

test("every SKILL id is a real skill in the course map", () => {
  const map = repo("content/course-map/course-map.csv");
  for (const [name, id] of Object.entries(SKILL)) assert.ok(map.includes(id), `${name}: ${id}`);
});

test("the batch limit matches the server's", () => {
  const m = repo("backend/knowledge/services.py").match(/^MAX_RESULTS_PER_ROUND = (\d+)/m);
  assert.ok(m);
  assert.equal(MAX_RESULTS, Number(m[1]));
});

test("a no-solution question is its own skill even when it needs distributing", () => {
  assert.equal(linearSkill("Which equation has no solution? 2(x + 1) = 2x + 3"), SKILL.linearSpecial);
  assert.equal(linearSkill("How many solutions? INFINITELY MANY or one"), SKILL.linearSpecial);
});

test("only the distribution trap adds a tag the text can't show", () => {
  assert.equal(linearSkill("3x = 12", "distribution_error"), SKILL.distribute);
  for (const trap of ["sign_error", "partial_division", "wrong_quantity"] as const) assert.equal(linearSkill("3x = 12", trap), SKILL.linearSolve, trap);
  assert.equal(linearSkill("x(3) = 12"), SKILL.linearSolve);  // a bracket with no sum or difference isn't distributing
});

test("bank items are tagged by game and key, and unknown ones aren't reported", () => {
  assert.equal(bankSkill("transition-match", "anything"), SKILL.transitions);
  assert.equal(bankSkill("context-clues", ""), SKILL.wordsInContext);
  assert.equal(bankSkill("comma-splice-sprint", "cs-02-semicolon"), SKILL.semicolons);
  assert.equal(bankSkill("comma-splice-sprint", "cs-99-new"), undefined);
  assert.equal(bankSkill("comma-splice-sprint", ""), undefined);
  assert.equal(bankSkill("not-a-game", "cs-01"), undefined);
});

test("SKILL_UNIT drops only a trailing skill number", () => {
  assert.equal(SKILL_UNIT("BOTH-MATH-U01-S02"), "BOTH-MATH-U01");
  assert.equal(SKILL_UNIT("BOTH-MATH-U01"), "BOTH-MATH-U01");
  assert.equal(SKILL_UNIT("BOTH-S1-MATH-U01-S12"), "BOTH-S1-MATH-U01");
});

test("SkillLog times each item from the previous one, in tenths of a second", (t) => {
  let now = 1_000_000;
  t.mock.method(Date, "now", () => now);
  const log = new SkillLog();
  now += 2_340;
  log.add(SKILL.percents, true, 4);
  now += 50;
  log.add(SKILL.percents, false, 4);
  now += 1_000;
  log.add(undefined, true, 4); // untagged, but it still moves the clock
  now += 700;
  log.add(SKILL.percents, true, 4);
  assert.deepEqual(log.results.map((r) => r.seconds), [2.3, 0.1, 0.7]);
});
