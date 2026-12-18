import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { test } from "node:test";

// #46: there's no AI tutor at launch. The parent pages, the settings pages and both onboarding flows must not
// mention one. Other student pages are out of scope for this check.
const src = (p: string) => new URL(`../${p}`, import.meta.url);
const files = [
  ...readdirSync(src("pages/parent")).map((f) => `pages/parent/${f}`),
  ...readdirSync(src("components/parent")).map((f) => `components/parent/${f}`),
  "pages/app/Account.tsx",
  "pages/app/Onboarding.tsx",
];
const BANNED = /tutor|ask\s*ace/i;

/** Drop comments so a code note that explains the rule doesn't trip it; only shipped text counts. */
const shipped = (code: string) => code.replace(/\/\*[\s\S]*?\*\//g, "").replace(/(^|[^:])\/\/.*$/gm, "$1");

test("no tutor or Ask Ace wording in parent, settings or onboarding copy", () => {
  assert.ok(files.length >= 8, files.join(", "));
  for (const f of files) {
    const hit = shipped(readFileSync(src(f), "utf8")).match(BANNED);
    assert.equal(hit, null, `${f}: "${hit?.[0]}"`);
  }
});
