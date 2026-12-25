import assert from "node:assert/strict";
import { test } from "node:test";
import { excerptFor, hasMarker } from "./actDxExcerpt.ts";

const paras = [
  "Each June the count begins. The project {{1|have begun}} to change things. Nobody expected that. It went on for years.",
  "Counts can vary. A volunteer who {{5|arrives late, after it has started,}} may miss it. {{6|Therefore,}} Pratt argues for it. Collected over years, {{7|Pratt believes that errors cancel out.}}",
  "Results surprised Dr. Lee. Mowed fields had fewer flashes.{{8}} Larvae live in soil. Several {{9|residents}} agreed.{{10}}",
];

test("an underlined part comes with its sentence and the one before", () => {
  assert.equal(excerptFor(paras, 1), "Each June the count begins. The project {{1|have begun}} to change things.");
  assert.equal(excerptFor(paras, 6), "A volunteer who {{5|arrives late, after it has started,}} may miss it. {{6|Therefore,}} Pratt argues for it.");
});

test("a part at the start or end of its paragraph stays inside the paragraph", () => {
  assert.equal(excerptFor(paras, 5), "Counts can vary. A volunteer who {{5|arrives late, after it has started,}} may miss it.");
  assert.equal(excerptFor(paras, 7), "{{6|Therefore,}} Pratt argues for it. Collected over years, {{7|Pratt believes that errors cancel out.}}");
});

test("an underlined part that holds a whole sentence is never cut", () => {
  const p = ["One. Two {{3|ends here. And a second}} sentence. Three. Four."];
  assert.equal(excerptFor(p, 3), "One. Two {{3|ends here. And a second}} sentence.");
});

test("a position marker gives the whole paragraph; a question with no marker gives nothing", () => {
  assert.equal(excerptFor(paras, 8), paras[2]);
  assert.equal(excerptFor(paras, 10), paras[2]);
  assert.equal(excerptFor(paras, 4), null);
  assert.equal(excerptFor([], 1), null);
});

test("every excerpt still holds its question's marker, even after an abbreviation", () => {
  for (const n of [1, 5, 6, 7, 9]) assert.match(excerptFor(paras, n) || "", new RegExp(`\\{\\{${n}\\|`));
  assert.ok(hasMarker(paras, 9));
  assert.ok(!hasMarker(paras, 4));
});

test("a title, abbreviation or initial does not end a sentence", () => {
  const one = (text: string) => excerptFor([`Zero. One. ${text} Three. Four.`], 2);
  for (const text of [
    "A study by Dr. Lee {{2|show}} this.",
    "Mr. Ito and Mrs. Ito met Ms. Park on St. Mark's Place, which {{2|were}} busy.",
    "Oaks vs. Elms, pines, etc. Still, it {{2|matter}} less.",
    "Some trees, e.g. Oaks and, i.e. Elms, {{2|grows}} slowly.",
    "The U.S. Army and J. K. Lee {{2|agrees}} on it.",
    "It weighs 3 lbs. more, which {{2|surprise}} people.",
  ]) assert.equal(one(text), `One. ${text}`, text);
});

test("a real sentence end is still found after a short word, a number or the word I", () => {
  assert.equal(excerptFor(["It was Mrs. Ito. She left at 3. Tom and I. Then it {{2|rain}}. Five."], 2), "Tom and I. Then it {{2|rain}}.");
  assert.equal(excerptFor(["He is my dr. Really. We met in the US. Now it {{2|rain}}."], 2), "We met in the US. Now it {{2|rain}}.");
});
