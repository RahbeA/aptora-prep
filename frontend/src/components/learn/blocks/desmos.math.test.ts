import assert from "node:assert/strict";
import { test } from "node:test";
import { typedMatches } from "./desmos.math.ts";

test("a typed point matches with or without parentheses and spaces", () => {
  const c = { type: "point" as const, answer: [7, 16] as [number, number] };
  for (const t of ["(7, 16)", "7,16", " ( 7 ,16 ) ", "(7.001, 15.999)"]) assert.equal(typedMatches(c, t), true, t);
  for (const t of ["(16, 7)", "7", "(7, 16, 1)", "seven", ""]) assert.equal(typedMatches(c, t), false, t);
});

test("a typed value takes decimals and fractions within the tolerance", () => {
  assert.equal(typedMatches({ type: "value", answer: 3.5 }, "7/2"), true);
  assert.equal(typedMatches({ type: "value", answer: 22 }, "22"), true);
  assert.equal(typedMatches({ type: "value", answer: 22 }, "22.5"), false);
  assert.equal(typedMatches({ type: "value", answer: 22, tol: 1 }, "22.5"), true);
  assert.equal(typedMatches({ type: "value", answer: -4 }, "-4"), true);
});

test("expression checks only grade the graph", () => {
  assert.equal(typedMatches({ type: "expression", answer: "4x^7" }, "4x^7"), false);
});

test("phone keyboards: Unicode minus, a leading point and negatives all read as numbers", () => {
  const p = { type: "point" as const, answer: [-2, 0.5] as [number, number] };
  for (const t of ["(-2, .5)", "(−2, 0.5)", "−2,.5", "(–2, +.5)", "(-2., 0.50)"]) assert.equal(typedMatches(p, t), true, t);
  assert.equal(typedMatches({ type: "value", answer: -0.25 }, "−.25"), true);
  assert.equal(typedMatches({ type: "value", answer: -0.25 }, "-1/4"), true);
  assert.equal(typedMatches({ type: "value", answer: -0.25 }, "1/−4"), true);
  for (const t of [".", "-", "--2", "2..5", "1/0"]) assert.equal(typedMatches({ type: "value", answer: 2 }, t), false, t);
});
