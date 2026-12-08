import assert from "node:assert/strict";
import { test } from "node:test";
import { angles, geoTest, moveCorner, type Tri } from "./geometry.math.ts";

test("rounded angles always add to exactly 180", () => {
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let n = 0; n < 2000; n++) {
    const p = [0, 1, 2].map(() => [40 + rnd() * 520, 40 + rnd() * 360]) as Tri;
    const d = angles(p);
    if (d.some((x) => Number.isNaN(x))) continue;
    assert.equal(d[0] + d[1] + d[2], 180, JSON.stringify(p));
  }
});

test("right angles and equal angles", () => {
  const right: Tri = [[140, 340], [460, 340], [140, 130]];
  assert.equal(angles(right)[0], 90);
  assert.ok(geoTest({ right_angle: true }, right));
  const iso: Tri = [[100, 340], [500, 340], [300, 100]];
  assert.ok(geoTest({ two_equal: true }, iso));
  assert.ok(!geoTest({ two_equal: true }, [[110, 340], [490, 360], [330, 80]]));
});

test("corners stay on the board and the triangle never goes flat", () => {
  const p: Tri = [[140, 340], [460, 340], [140, 130]];
  assert.deepEqual(moveCorner(p, 2, [999, -50])?.[2], [560, 40]);
  assert.equal(moveCorner(p, 2, [300, 340]), null);
});
