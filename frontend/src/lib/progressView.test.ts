import assert from "node:assert/strict";
import { test } from "node:test";
import { firstBadgeHint, meters, orderGames, showHabits } from "./progressView.ts";

const badge = (name: string, current: number, total: number, earned: string | null = null) => ({ name, desc: `Do ${name}`, earned, current, total });
const game = (slug: string, subject: "math" | "english" | null, category = "Quick") => ({ slug, category, subject });

test("the first-badge line never claims a diagnostic is the only way", () => {
  const none = firstBadgeHint({ groups: [{ items: [badge("Baseline", 0, 1), badge("Game On", 0, 10)] }] });
  assert.doesNotMatch(none, /one diagnostic away/);
  assert.match(none, /Familiar on a skill/);
  const near = firstBadgeHint({ groups: [{ items: [badge("Game On", 2, 10), badge("Three in a Row", 2, 3), badge("Done", 1, 1, "2026-12-01")] }] });
  assert.equal(near, "Closest: Three in a Row, 2 of 3. Do Three in a Row.");
});

test("test habits stay hidden until there is evidence behind them", () => {
  assert.equal(showHabits(0, {}), false);
  assert.equal(showHabits(0, { math: { items: 8 } }), false, "8 answers can't show that pacing is fine");
  assert.equal(showHabits(0, { math: { items: 3 }, english: { items: 10 } }), true);
  assert.equal(showHabits(1, { math: { items: 4 } }), true, "a raised flag is evidence");
});

test("games lead with the weaker subject and the daily game is not listed twice", () => {
  const games = [game("a-or-b", "english"), game("beat-ace", "math"), game("boss-level", null, "Arcade"), game("context-clues", "english", "Vocabulary")];
  const slugs = (focus: "math" | "english" | null, cat = "All", daily = "boss-level") => orderGames({ games, daily, focus }, cat).map((g) => g.slug);
  assert.deepEqual(slugs(null), ["a-or-b", "beat-ace", "context-clues"]);
  assert.deepEqual(slugs("math"), ["beat-ace", "a-or-b", "context-clues"]);
  assert.deepEqual(slugs("english", "All", "a-or-b"), ["context-clues", "beat-ace", "boss-level"]);
  assert.deepEqual(slugs("math", "Arcade"), ["boss-level"], "a category filter still shows its daily game");
});

test("kart gaps are singular at one meter", () => {
  assert.equal(meters(1.2), "1 meter");
  assert.equal(meters(0.1), "1 meter");
  assert.equal(meters(12.6), "13 meters");
});
