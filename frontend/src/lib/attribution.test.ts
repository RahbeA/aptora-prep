import assert from "node:assert/strict";
import { test } from "node:test";
import { choose, cleanReferrer, encodeCookie, fromLanding, hasCampaign, parseCookie } from "./attribution.ts";

const wellFormed = (s: string) => !/[\ud800-\udbff](?![\udc00-\udfff])|(?<![\ud800-\udbff])[\udc00-\udfff]/.test(s);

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

test("caps by code point, never leaving half an emoji", () => {
  const a = fromLanding(`?utm_source=${"a".repeat(99)}${encodeURIComponent("😀")}x&series=${encodeURIComponent("beat​-‮ace⁩")}`, "/", "");
  assert.equal(a.utm_source, "a".repeat(99) + "😀");
  assert.equal(a.series, "beat-ace");
  for (const v of Object.values(a)) assert.ok(wellFormed(v), v);
  const lone = parseCookie(encodeURIComponent('{"utm_source":"tiktok\\ud83d","ep":"4"}'));
  assert.equal(lone?.utm_source, "tiktok");
  const big = Object.fromEntries(Object.keys(a).map((k) => [k, "😀".repeat(39) + "é".repeat(200)])) as typeof a;
  const shortened = parseCookie(encodeCookie(big))!;
  for (const v of Object.values(shortened)) assert.ok(wellFormed(v), v);
});

test("drops percent-encoded emails", () => {
  const a = fromLanding("?utm_term=sam%2540gmail.com&ref=%25E0%25A4%25A", "/u/sam%40gmail.com", "https://x.com/u/sam%40gmail.com");
  assert.equal(a.utm_term, "");
  assert.equal(a.landing_path, "");
  assert.equal(a.referrer, "");
  assert.equal(a.ref, "%E0%A4%A"); // not decodable: kept, no error
});

test("first touch wins, but a campaign replaces a direct visit", () => {
  const direct = fromLanding("", "/", "");
  const tiktok = fromLanding("?utm_source=tiktok&series=beat-ace&ep=4", "/", "");
  const youtube = fromLanding("?utm_source=youtube&series=a-or-b&ep=9", "/faq", "");
  assert.deepEqual(choose(null, direct), { value: direct, write: true });
  assert.deepEqual(choose(direct, fromLanding("", "/about", "")), { value: direct, write: false });
  assert.deepEqual(choose(direct, tiktok), { value: tiktok, write: true });
  assert.deepEqual(choose(tiktok, youtube), { value: tiktok, write: false });
  assert.deepEqual(choose(tiktok, direct), { value: tiktok, write: false });
  assert.ok(hasCampaign(fromLanding("?ep=2", "/", "")));
});
