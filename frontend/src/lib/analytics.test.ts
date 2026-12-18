import assert from "node:assert/strict";
import { test } from "node:test";
import { isLandingPath, setSender, track } from "./analytics.ts";

test("only client-allowlisted events reach the backend", () => {
  const sent: [string, Record<string, unknown>][] = [];
  setSender((name, props) => sent.push([name, props]));
  track("onboarding_step", { step: "exam" });
  track("waitlist_cta_click", { location: "hero" });
  track("diagnostic_complete", { score: "3" });
  track("page_view", {}, "/pricing");
  track("page_view", {}, "/app/dashboard");
  assert.deepEqual(sent, [
    ["onboarding_step", { step: "exam" }],
    ["landing_view", { path: "/pricing" }],
  ]);
});

test("landing paths", () => {
  assert.equal(isLandingPath("/"), true);
  assert.equal(isLandingPath("/diagnostics/math"), true);
  assert.equal(isLandingPath("/application"), true);
  assert.equal(isLandingPath("/app"), false);
  assert.equal(isLandingPath("/ops/analytics"), false);
  assert.equal(isLandingPath("/signup"), false);
});
