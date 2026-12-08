import assert from "node:assert/strict";
import { test } from "node:test";
import { angleOf, ratios, show, triangleAngle, trigTest } from "./trig.math.ts";

test("tan is undefined straight up and down, never huge", () => {
  assert.equal(ratios(90).tan, null);
  assert.equal(ratios(270).tan, null);
  assert.equal(show(ratios(90).tan), "None");
  assert.equal(show(ratios(90).cos), "0");
  assert.equal(show(ratios(180).sin), "0");
  assert.equal(show(ratios(135).cos), "−0.71");
  assert.equal(ratios(45).tan, 1);
});

test("goals: sin equals cos, half the hypotenuse", () => {
  assert.ok(trigTest({ sin_eq_cos: true }, { mode: "circle", angle: 45 }));
  assert.ok(trigTest({ sin_eq_cos: true }, { mode: "circle", angle: 225 }));
  assert.ok(!trigTest({ sin_eq_cos: true }, { mode: "circle", angle: 44 }));
  assert.ok(trigTest({ mode: "triangle", sin: 0.5 }, { mode: "triangle", angle: 30 }));
  assert.ok(!trigTest({ mode: "triangle", sin: 0.5 }, { mode: "circle", angle: 30 }));
});

test("dragging maps to whole degrees", () => {
  assert.equal(angleOf(1, 0), 0);
  assert.equal(angleOf(0, 1), 90);
  assert.equal(angleOf(0, -1), 270);
  assert.equal(angleOf(-1, -0.0001), 180);
  assert.equal(triangleAngle(90), 85);
  assert.equal(triangleAngle(2), 5);
});
