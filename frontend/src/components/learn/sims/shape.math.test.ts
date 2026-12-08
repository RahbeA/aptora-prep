import assert from "node:assert/strict";
import { test } from "node:test";
import { canDouble, compare, double, measures, SHAPE_START, shapeTest, type ShapeState } from "./shape.math.ts";

const st = (p: Partial<ShapeState>): ShapeState => ({ ...SHAPE_START, ...p });

test("area 24, and area 24 with perimeter 20", () => {
  assert.ok(shapeTest({ area: 24 }, st({ w: 8, h: 3 })));
  assert.ok(!shapeTest({ area: 24, perimeter: 20 }, st({ w: 8, h: 3 })));
  assert.ok(shapeTest({ area: 24, perimeter: 20 }, st({ w: 6, h: 4 })));
});

test("triangle 12, circle 9π, box 24", () => {
  assert.ok(shapeTest({ mode: "triangle", area: 12 }, st({ mode: "triangle", w: 6, h: 4 })));
  assert.ok(shapeTest({ mode: "circle", area_pi: 9 }, st({ mode: "circle", r: 3 })));
  assert.equal(measures(st({ mode: "circle", r: 3 })).area_pi, 9);
  assert.ok(shapeTest({ volume: 24 }, st({ mode: "box", l: 4, d: 3, t: 2 })));
  assert.equal(measures(st({ mode: "box", l: 4, d: 3, t: 2 })).surface, 52);
});

test("doubling shows the scale factor", () => {
  const d = double(st({ w: 3, h: 3 }));
  assert.equal(d.w, 6);
  assert.deepEqual(d.old, [3, 3]);
  assert.equal(compare(d), "Sides × 2. Perimeter × 2. Area × 4, from 9 to 36.");
  assert.ok(shapeTest({ doubled: true }, d));
  assert.ok(!canDouble(st({ w: 7, h: 3 })));
  assert.equal(compare(double(st({ mode: "box", l: 3, d: 2, t: 2 }))), "Sides × 2. Surface area × 4. Volume × 8, from 12 to 96.");
  assert.equal(compare(double(st({ mode: "triangle", w: 3, h: 5 }))), "Sides × 2. Perimeter × 2. Area × 4, from 7.5 to 30.");
});
