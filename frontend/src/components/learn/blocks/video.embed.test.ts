import assert from "node:assert/strict";
import { test } from "node:test";
import { CAPTIONS_KEY, embedUrl, readCaptions, saveCaptions } from "./video.embed.ts";

const O = "https://aptora.test";

test("captions start on by default for every provider", () => {
  assert.match(embedUrl("youtube", "abc", 0, O), /cc_load_policy=1/);
  assert.match(embedUrl("cloudflare", "abc", 0, O), /defaultTextTrack=en/);
  const mux = embedUrl("mux", "abc", 0, O);
  assert.match(mux, /player=mux-player/);
  assert.doesNotMatch(mux, /default-hidden-captions/);
});

test("captions off leaves the track in the player but does not show it at the start", () => {
  assert.doesNotMatch(embedUrl("youtube", "abc", 0, O, false), /cc_load_policy/);
  assert.doesNotMatch(embedUrl("cloudflare", "abc", 0, O, false), /defaultTextTrack/);
  assert.match(embedUrl("mux", "abc", 0, O, false), /player=mux-player.*default-hidden-captions=true/);
});

test("the start time and the id are kept, whichever way captions are set", () => {
  for (const on of [true, false]) {
    assert.match(embedUrl("youtube", "a b", 12.9, O, on), /embed\/a%20b\?.*start=12&origin=https%3A%2F%2Faptora\.test$/);
    assert.match(embedUrl("cloudflare", "abc", 75, O, on), /startTime=75s$/);
    assert.match(embedUrl("mux", "abc", -4, O, on), /^https:\/\/player\.mux\.com\/abc\?.*start-time=0/);
  }
});

test("the captions choice is remembered, and defaults to on", () => {
  const data = new Map<string, string>();
  const store = { getItem: (k: string) => data.get(k) ?? null, setItem: (k: string, v: string) => void data.set(k, v) };
  assert.equal(readCaptions(store), true);
  saveCaptions(store, false);
  assert.equal(data.get(CAPTIONS_KEY), "off");
  assert.equal(readCaptions(store), false);
  saveCaptions(store, true);
  assert.equal(readCaptions(store), true);
});

test("no storage, or storage that throws, falls back to captions on", () => {
  assert.equal(readCaptions(undefined), true);
  const broken = { getItem: () => { throw new Error("blocked"); }, setItem: () => { throw new Error("blocked"); } };
  assert.equal(readCaptions(broken), true);
  assert.doesNotThrow(() => saveCaptions(broken, false));
});
