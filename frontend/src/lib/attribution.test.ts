import assert from "node:assert/strict";
import { test } from "node:test";
import { cleanReferrer, encodeCookie, fromLanding, parseCookie } from "./attribution.ts";

test("reads every first-touch field from the landing URL", () => {
  const a = fromLanding(
    "?utm_source=tiktok&utm_medium=social&utm_campaign=launch&utm_content=clip-a&utm_term=act+math&ref=MSRIVERA&series=beat-ace&ep=4",
    "/",
    "https://www.tiktok.com/@aptora?lang=en",
  );
  assert.deepEqual(a, {
    utm_source: "tiktok", utm_medium: "social", utm_campaign: "launch", utm_content: "clip-a", utm_term: "act math",
    ref: "MSRIVERA", series: "beat-ace", ep: "4", landing_path: "/", referrer: "https://www.tiktok.com/@aptora",
  });
});

test("caps values, drops emails and control characters", () => {
  const a = fromLanding(`?utm_source=${"s".repeat(500)}&ep=${"9".repeat(50)}&utm_term=sam%40example.com&series=a%0Ab`, "/x", "");
  assert.equal(a.utm_source.length, 100);
  assert.equal(a.ep.length, 16);
  assert.equal(a.utm_term, "");
  assert.equal(a.series, "ab");
  assert.equal(a.referrer, "");
});

test("referrer keeps origin and path only", () => {
  assert.equal(cleanReferrer("https://www.google.com/search?q=sam+lee#x"), "https://www.google.com/search");
  assert.equal(cleanReferrer("javascript:alert(1)"), "");
  assert.equal(cleanReferrer("not a url"), "");
});

test("cookie round-trips and stays small", () => {
  const a = fromLanding("?utm_source=tiktok&series=beat-ace&ep=4", "/", "");
  assert.deepEqual(parseCookie(encodeCookie(a)), a);
  const big = fromLanding(`?utm_source=${"é".repeat(100)}&utm_medium=${"é".repeat(100)}&utm_campaign=${"é".repeat(100)}`, "/", "");
  assert.ok(encodeCookie(big).length <= 3000);
  assert.equal(parseCookie("%7Bbroken"), null);
  assert.equal(parseCookie(encodeURIComponent("[1]")), null);
});
