import assert from "node:assert/strict";
import { test } from "node:test";
import { fitMove, NUMBER_START, numberTest, sentence, type NumberState } from "./number.math.ts";

const st = (p: Partial<NumberState>): NumberState => ({ ...NUMBER_START, ...p });

test("adding and subtracting as moves", () => {
  assert.equal(fitMove(8, 5), 2);
  assert.equal(fitMove(-3, -10), -7);
  assert.deepEqual(sentence(st({ start: 2, move: -8 })), { eq: "2 + (−8) = −6", note: "Same as 2 − 8" });
  assert.deepEqual(sentence(st({ start: -3, move: 5 })), { eq: "−3 + 5 = 2", note: "Same as −3 − (−5)" });
  assert.ok(numberTest({ start: -3, end: 2 }, st({ start: -3, move: 5 })));
  assert.ok(numberTest({ start: 2, end: -6 }, st({ start: 2, move: -8 })));
});

test("inequalities and absolute value", () => {
  const ge = st({ mode: "inequality", op: ">=", edge: -2, test: -2 });
  assert.equal(sentence(ge).eq, "x ≥ −2");
  assert.ok(numberTest({ op: ">=", edge: -2, test_in: true }, ge));
  assert.ok(!numberTest({ test_in: true }, { ...ge, op: ">" }));
  assert.equal(sentence(st({ mode: "absolute", center: 1, distance: 3 })).eq, "|x − 1| = 3");
  assert.equal(sentence(st({ mode: "absolute", center: -2, distance: 0 })).note, "Only x = −2");
  assert.equal(sentence(st({ mode: "absolute", center: 0, distance: 4 })).note, "x = −4 or x = 4");
});
