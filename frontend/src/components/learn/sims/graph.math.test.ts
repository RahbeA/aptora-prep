import assert from "node:assert/strict";
import { test } from "node:test";
import { equation, GRAPH_START, graphTest, yAt } from "./graph.math.ts";

const line = (m: number, b: number) => ({ ...GRAPH_START, mode: "line" as const, m, b });
const par = (a: number, h: number, k: number) => ({ ...GRAPH_START, mode: "parabola" as const, a, h, k });

test("equations read naturally", () => {
  assert.equal(equation(line(2, 2)), "y = 2x + 2");
  assert.equal(equation(line(1, -3)), "y = x − 3");
  assert.equal(equation(line(-1, 0)), "y = −x");
  assert.equal(equation(line(0, -4)), "y = −4");
  assert.equal(equation(line(0.5, 0)), "y = 0.5x");
  assert.equal(equation(par(1, 1, -4)), "y = (x − 1)² − 4");
  assert.equal(equation(par(-0.5, -2, 0)), "y = −0.5(x + 2)²");
  assert.equal(equation(par(1, 0, 3)), "y = x² + 3");
  assert.equal(equation(par(0, 2, 3)), "y = 3");
});

test("goals: through a point and exact values", () => {
  assert.equal(yAt(line(2, 2), 2), 6);
  assert.ok(graphTest({ mode: "line", through: [0, 2] }, line(2, 2)));
  assert.ok(graphTest({ through: [2, 6] }, line(2, 2)));
  assert.ok(!graphTest({ through: [2, 6] }, line(1.5, 2)));
  assert.ok(!graphTest({ mode: "parabola", through: [0, 2] }, line(2, 2)));
  assert.ok(graphTest({ h: 1, k: -4 }, par(1, 1, -4)));
  assert.ok(graphTest({ mode: "parabola", through: [3, 0] }, par(1, 1, -4)));
});
