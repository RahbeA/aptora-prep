import assert from "node:assert/strict";
import { test } from "node:test";
import { clampPos } from "./desmosPanel.math.ts";

test("the panel's grip never leaves the screen", () => {
  assert.deepEqual(clampPos(-300, 100, 1366, 768), { x: 0, y: 100 });
  assert.deepEqual(clampPos(2000, 2000, 1366, 768), { x: 1286, y: 720 });
  assert.deepEqual(clampPos(400, -50, 1366, 768), { x: 400, y: 8 });
});

test("a smaller window pulls a moved panel back", () => {
  const p = clampPos(1200, 600, 1366, 768);
  assert.deepEqual(clampPos(p.x, p.y, 800, 500), { x: 720, y: 452 });
});
