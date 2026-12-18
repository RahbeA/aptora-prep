import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

// index.ts uses bundler-style imports node can't load, so read the list it exports.
test("the public mini-diagnostics leave ACT Science out while it's coming soon", () => {
  const src = readFileSync(new URL("../../src/diagnostics/index.ts", import.meta.url), "utf8");
  const list = /export const diagnostics = \[([^\]]*)\]/.exec(src);
  assert.ok(list, "diagnostics list not found");
  assert.deepEqual(list[1].split(",").map((s) => s.trim()).sort(), ["english", "math", "reading"]);
  assert.doesNotMatch(src, /from "\.\/science"/);
});
