import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { GAME_DEFS } from "../content/games.ts";
import { BOSS_UNIT_QUESTIONS } from "./bossBank.ts";
import { bossPool, bossUnit, bossUnits, MIN_POOL, tauntsFor } from "./bossUnits.ts";
import { BOAT_QUESTIONS, BOSS_FINAL, BOSS_QUESTIONS, KART_QUESTIONS, KART_SHORTCUTS, TOWER_QUESTIONS } from "./content.ts";
import { GRAMMAR_PAIRS } from "./grammarBank.ts";
import { askFor, BEAT_ACE, GRAMMAR_ANSWERS, GRAMMAR_RIGHT, GRAMMAR_WRONG, grammarPairs, SPRINT, TRAP_HUNT } from "./quick.ts";
import { bankSkill, linearSkill, MAX_RESULTS, SKILL, SKILL_UNIT, SkillLog } from "./skills.ts";

const repo = (path: string) => readFileSync(new URL(`../../../${path}`, import.meta.url), "utf8");

/** Minimal RFC 4180 reader: quoted fields may hold commas, newlines and doubled quotes. */
function csv(text: string): Record<string, string>[] {
  const rows: string[][] = [];
  let row: string[] = [], cell = "", quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i + 1] === '"') { cell += '"'; i++; }
      else if (c === '"') quoted = false;
      else cell += c;
    } else if (c === '"') quoted = true;
    else if (c === ",") { row.push(cell); cell = ""; }
    else if (c === "\n" || c === "\r") {
      if (c === "\r" && text[i + 1] === "\n") i++;
      row.push(cell); cell = "";
      if (row.some((x) => x)) rows.push(row);
      row = [];
    } else cell += c;
  }
  if (cell || row.length) { row.push(cell); rows.push(row); }
  const [head, ...body] = rows;
  return body.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i] ?? ""])));
}

const MAPPED = new Map(csv(repo("content/course-map/interactives.csv")).filter((r) => r.kind === "game").map((r) => [r.interactive_id, new Set(r.skill_ids.split(";").filter(Boolean))]));

/** game_items.py SPLICES rows as (key, text, ok, why). */
const SPLICES = [...repo("backend/learning/content/game_items.py").matchAll(/\('(cs-\d\d-[^']*)', (["'])(.*?)\2, (True|False), (["'])(.*?)\5\)/g)]
  .map((m) => ({ key: m[1], text: m[3].replace(/\\'/g, "'"), ok: m[4] === "True", why: m[6].replace(/\\'/g, "'") }));
const bankKeys = (name: string) => [...repo("backend/learning/content/game_items.py").split(`${name} = [`)[1].split("\n]")[0].matchAll(/\('([a-z]{2}-\d\d[^']*)'/g)].map((m) => m[1]);

const many = <T,>(n: number, make: () => T) => Array.from({ length: n }, make);

/** Every skill each game can report. */
const REPORTED: Record<string, (string | undefined)[]> = {
  "tower-defense": TOWER_QUESTIONS.map((q) => q.skill),
  "kart-race": [...KART_QUESTIONS, ...KART_SHORTCUTS].map((q) => q.skill),
  "boat-race": BOAT_QUESTIONS.map((q) => q.skill),
  "boss-level": [...BOSS_QUESTIONS, BOSS_FINAL, ...bossUnits().flatMap((u) => { const b = bossUnit(u)!; return [...b.questions, b.final]; })].map((q) => q.skill),
  "a-or-b": many(20, grammarPairs).flat().map((q) => q.skill),
  "beat-ace": BEAT_ACE.map((q) => q.skill),
  "speed-sprint": SPRINT.flat().map((q) => q.skill),
  "trap-hunter": TRAP_HUNT.map((q) => q.skill),
  "comma-splice-sprint": bankKeys("SPLICES").map((k) => bankSkill("comma-splice-sprint", k)),
  "transition-match": bankKeys("TRANSITIONS").map((k) => bankSkill("transition-match", k)),
  "context-clues": bankKeys("CLUES").map((k) => bankSkill("context-clues", k)),
  "percent-blitz": many(400, GAME_DEFS["percent-blitz"].generate!).map((q) => q.skill),
  "cancel-out": many(100, GAME_DEFS["cancel-out"].generate!).map((q) => q.skill),
};

test("all 13 skill games report results", () => {
  assert.equal(Object.keys(REPORTED).length, 13);
  for (const game of Object.keys(REPORTED)) assert.ok(MAPPED.has(game), `${game} is not a game in interactives.csv`);
});

test("every item is tagged, and only with skills interactives.csv maps to its game", () => {
  for (const [game, skills] of Object.entries(REPORTED)) {
    assert.ok(skills.length > 0, game);
    for (const s of skills) {
      assert.ok(s, `${game} has an untagged item`);
      assert.ok(MAPPED.get(game)!.has(s!), `${game} reports ${s}, which interactives.csv doesn't map to it`);
    }
  }
});

test("percent change and the other percent items get their own skills", () => {
  const skills = new Set(REPORTED["percent-blitz"]);
  assert.deepEqual([...skills].sort(), [SKILL.percents, SKILL.percentChange].sort());
});

test("A or B is grammar: one correct and one incorrect sentence, copied word for word from the in-house banks", () => {
  assert.ok(SPLICES.length >= 24, "couldn't read SPLICES from game_items.py");
  const right = new Set(SPLICES.filter((s) => s.ok).map((s) => s.text));
  const wrong = new Map(SPLICES.filter((s) => !s.ok).map((s) => [s.text, s.why]));
  for (const r of GRAMMAR_RIGHT) assert.ok(right.has(r), `not a correct sentence in SPLICES: ${r}`);
  for (const [text, , why] of GRAMMAR_WRONG) assert.equal(wrong.get(text), why, `not an incorrect sentence in SPLICES: ${text}`);
  for (const [, skill, r, w, why] of GRAMMAR_PAIRS) {
    right.add(r);
    wrong.set(w, why);
    assert.notEqual(r, w, skill);
  }
  const deck = grammarPairs();
  assert.equal(deck.length, GRAMMAR_WRONG.length + GRAMMAR_PAIRS.length, "every pair is in the deck once");
  for (const p of many(20, grammarPairs).flat()) {
    assert.equal(p.options.length, 2);
    assert.ok(right.has(p.options[p.answer]), "the answer is the correct sentence");
    assert.ok(wrong.has(p.options[1 - p.answer]), "the other one is incorrect");
    assert.equal(p.text, p.options[1 - p.answer], "a miss lists the incorrect sentence");
    assert.equal(p.why, wrong.get(p.text));
    assert.equal(p.ask, askFor(p.skill!, p.options[p.answer], p.text));
  }
});

test("A or B asks about punctuation only when the two sentences differ in punctuation alone", () => {
  const P = "Which sentence is punctuated correctly?", W = "Which sentence is written correctly?";
  assert.equal(askFor("BOTH-ENG-U02-S03", "I ran; she walked.", "I ran, she walked."), P);
  assert.equal(askFor("BOTH-ENG-U02-S03", "The soup was hot; we let it cool.", "The soup was hot; letting it cool."), W);
  assert.equal(askFor("BOTH-ENG-U02-S01", "We left after the game ended.", "We left. After the game ended."), W, "fragments");
  assert.equal(askFor("BOTH-ENG-U02-S07", "Because it rained, we stayed in.", "It rained, so we stayed in."), W, "subordination");
  assert.equal(askFor("BOTH-ENG-U04-S01", "The box sits here.", "The box sit here."), W);
  for (const [id, skill, r, w] of GRAMMAR_PAIRS) if (/^BOTH-ENG-U02-S0[17]$/.test(skill)) assert.equal(askFor(skill, r, w), W, id);
});

test("each A or B option matches exactly one known right sentence, so e2e bots can't pick the wrong side", () => {
  for (const p of grammarPairs()) {
    const hits = p.options.map((o) => GRAMMAR_ANSWERS.some((r) => o.includes(r)));
    assert.deepEqual(hits, p.options.map((_, i) => i === p.answer), p.options.join(" | "));
  }
});

test("A or B has at least 8 items for every grammar skill it is mapped to", () => {
  const count = new Map<string, number>();
  for (const p of grammarPairs()) count.set(p.skill!, (count.get(p.skill!) ?? 0) + 1);
  for (const skill of MAPPED.get("a-or-b")!) assert.ok((count.get(skill) ?? 0) >= 8, `${skill} has ${count.get(skill) ?? 0} pairs`);
  const ids = GRAMMAR_PAIRS.map(([id]) => id);
  assert.equal(new Set(ids).size, ids.length, "pair ids are unique");
  for (const [id, skill] of GRAMMAR_PAIRS) assert.ok(id.startsWith(`ab-${skill}-`), id);
  const sentences = GRAMMAR_PAIRS.flatMap(([, , r, w]) => [r, w]);
  assert.equal(new Set(sentences).size, sentences.length, "no sentence is used twice");
  // No dashes in on-screen text, except in the dashes-and-parentheses skill, where the dash is what is tested.
  for (const [id, skill, r, w, why] of GRAMMAR_PAIRS) {
    assert.doesNotMatch(why, /[\u2013\u2014]/, id);
    if (skill !== "BOTH-ENG-U03-S06") assert.doesNotMatch(r + w, /[\u2013\u2014]/, id);
  }
});

test("Boss Level unit review only uses that unit's skills", () => {
  assert.ok(bossUnits().includes("BOTH-MATH-U01") && bossUnits().includes("BOTH-MATH-U04"));
  const u = bossUnit("BOTH-MATH-U01")!;
  assert.ok(u.questions.length + 1 >= MIN_POOL);
  for (const q of [...u.questions, u.final]) assert.equal(SKILL_UNIT(q.skill!), "BOTH-MATH-U01", q.text);
  assert.equal(u.final.skill, SKILL.linearSpecial, "the final is the no-solution question");
  assert.ok(!u.questions.includes(u.final));
  assert.equal(new Set(u.questions.map((q) => q.text)).size, u.questions.length, "no repeats");
  assert.equal(bossUnit("BOTH-MATH-U99"), null);
  assert.equal(bossUnit(null), null);
  // With the Unicode minus counted, the banks have enough distribution questions for a U04 review.
  assert.ok(bossPool().filter((q) => SKILL_UNIT(q.skill!) === "BOTH-MATH-U04").length >= MIN_POOL);
  const u4 = bossUnit("BOTH-MATH-U04")!;
  for (const q of [...u4.questions, u4.final]) assert.equal(SKILL_UNIT(q.skill!), "BOTH-MATH-U04", q.text);
});

/** ACT and BOTH English, Math and Reading content units: everything but strategy (U00), test strategy (U90), test week (U99) and Science. */
const REVIEW_UNITS = [...new Set(csv(repo("content/course-map/course-map.csv"))
  .filter((r) => (r.test === "ACT" || r.test === "BOTH") && ["ENG", "MATH", "READ"].includes(r.section) && !/-U(00|90|99)$/.test(r.unit_id))
  .map((r) => r.unit_id))];

test("every ACT and BOTH content unit has a Boss Level review with at least 8 distinct questions", () => {
  assert.equal(REVIEW_UNITS.length, 34);
  assert.deepEqual(bossUnits(), REVIEW_UNITS, "in course-map order, and nothing else");
  for (const unit of REVIEW_UNITS) {
    const b = bossUnit(unit)!;
    assert.ok(b, unit);
    const all = [...b.questions, b.final];
    assert.ok(all.length >= 8, `${unit} has ${all.length}`);
    assert.equal(new Set(all.map((q) => q.text)).size, all.length, `${unit} repeats a question`);
    for (const q of all) assert.equal(SKILL_UNIT(q.skill!), unit, q.text);
    if (unit !== "BOTH-MATH-U01") assert.ok(b.end && !/minus/i.test(b.end.won + b.end.lost), `${unit} needs its own end lines`);
  }
});

test("only the linear equations fight taunts about minus signs", () => {
  assert.match(tauntsFor().miss + tauntsFor("BOTH-MATH-U01").idle, /minus|sign/);
  for (const unit of REVIEW_UNITS.filter((u) => u !== "BOTH-MATH-U01")) assert.doesNotMatch(Object.values(tauntsFor(unit)).join(" "), /minus|sign/i, unit);
});

test("Boss Level bank items are well formed", () => {
  const texts = new Set<string>();
  for (const q of BOSS_UNIT_QUESTIONS) {
    assert.ok(q.text.endsWith("?"), q.text);
    assert.ok(!texts.has(q.text), `repeated: ${q.text}`);
    texts.add(q.text);
    assert.equal(q.options.length, 4, q.text);
    assert.equal(new Set(q.options).size, 4, q.text);
    assert.ok(Number.isInteger(q.answer) && q.answer >= 0 && q.answer < 4, q.text);
    assert.ok(q.why.length > 0, q.text);
    if (!q.skill!.startsWith("BOTH-ENG-U03-S06")) assert.doesNotMatch(q.text + q.options.join("") + q.why, /[\u2013\u2014]/, q.text);
  }
});

test("the same equation gets the same skill in every game", () => {
  const all = [...BOSS_QUESTIONS, BOSS_FINAL, ...BOAT_QUESTIONS, ...TOWER_QUESTIONS, ...SPRINT.flat(), ...BEAT_ACE, ...KART_QUESTIONS, ...KART_SHORTCUTS, ...TRAP_HUNT];
  const seen = new Map<string, string>();
  for (const q of all) {
    if (!q.skill) continue;
    const k = q.text.replace(/^Solve\s+/i, "").replace(/\s+/g, " ").trim();
    const had = seen.get(k);
    if (had) assert.equal(q.skill, had, k);
    else seen.set(k, q.skill);
  }
  assert.equal(seen.get("2(x + 4) = 18"), SKILL.distribute);
});

test("distributing is spotted with the Unicode minus the banks use, as well as ASCII", () => {
  for (const t of ["5(x − 2) = 15", "−(x + 3) = 5", "-(x - 3) = 4", "3(x + 1) = 12", "4 − 2(x − 1) = 0"]) assert.equal(linearSkill(t), SKILL.distribute, t);
  for (const t of ["3x − 2 = 10", "−4x + 5 = 1", "2x = −(6)"]) assert.equal(linearSkill(t), SKILL.linearSolve, t);
  const tower = TOWER_QUESTIONS.find((q) => q.text.includes("5(x − 2) = 15"));
  if (tower) assert.equal(tower.skill, SKILL.distribute, tower.text);
});

test("distributing is spotted with an en dash or a written multiplication sign too", () => {
  for (const t of ["5(x – 2) = 15", "–(x + 3) = 5", "3·(x + 1) = 12", "−2 × (x − 4) = 6", "4×(2 – x) = 8"]) assert.equal(linearSkill(t), SKILL.distribute, t);
  for (const t of ["3x – 2 = 10", "2 · 3 = x", "x × 4 = 12"]) assert.equal(linearSkill(t), SKILL.linearSolve, t);
});

test("the U04 boss review stays playable and ends on distributing", () => {
  const pool = bossPool().filter((q) => SKILL_UNIT(q.skill!) === "BOTH-MATH-U04");
  assert.ok(pool.length >= MIN_POOL, `U04 pool is ${pool.length}, below MIN_POOL ${MIN_POOL}`);
  const u4 = bossUnit("BOTH-MATH-U04")!;
  assert.match(u4.end!.won + u4.end!.lost, /bracket/i);
  assert.equal(bossUnit("BOTH-MATH-U01")!.end, undefined, "U01 keeps the Sign Snatcher's own lines");
});

test("SkillLog skips untagged items, keeps choices in range and stops at the batch limit", () => {
  const log = new SkillLog();
  log.add(undefined, true, 4);
  log.add(SKILL.linearSolve, false, 1);
  log.add(SKILL.linearSolve, true, 9);
  assert.deepEqual(log.results.map((r) => [r.correct, r.choices]), [[false, 2], [true, 6]]);
  for (const r of log.results) assert.ok(Number.isFinite(r.seconds) && r.seconds >= 0);
  for (let i = 0; i < 100; i++) log.add(SKILL.linearSolve, true, 4);
  assert.equal(log.results.length, MAX_RESULTS);
});
