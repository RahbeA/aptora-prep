/** The part of an ACT diagnostic passage a question is about, for phones where the passage and the question
 * can't sit side by side. Passage paragraphs carry {{n|underlined text}} and {{n}} (position) markers. */

const MARKER = /\{\{(\d+)(?:\|([^}]*))?\}\}/g;
// A sentence ends at . ! or ? (plus closing quotes or brackets) followed by space and a capital, digit or opening quote.
const SENTENCE_END = /[.!?]["”’)\]]*\s+(?=["“‘(\[]?[A-Z0-9])/g;
// A period after one of these is not a sentence end: a title or common abbreviation ("by Dr. Lee", "the U.S. Army"),
// or a single capital initial ("J. K. Lee"). "I" is left out, since "I." usually does end a sentence.
const ABBREVIATION = /(?:^|[^A-Za-z.])(?:Dr|Mr|Mrs|Ms|St|vs|etc|e\.g|i\.e|U\.S|[A-HJ-Z])$/;

/** True when any paragraph has a marker for question `num`. */
export function hasMarker(paragraphs: string[], num: number) {
  return paragraphs.some((p) => [...p.matchAll(MARKER)].some((m) => Number(m[1]) === num));
}

/** The sentence with question `num`'s underlined part, plus the sentence before it (a transition needs that one),
 * still carrying its markers. A position marker ({{n}}) gives its whole paragraph, since those questions are about the text around it.
 * Null when the passage has no marker for the question. */
export function excerptFor(paragraphs: string[], num: number): string | null {
  for (const para of paragraphs) {
    // Plain text (markers swapped for their words) to find sentence ends in, with each marker's place in both strings.
    const marks: { n: number; bare: boolean; raw: [number, number]; plain: [number, number] }[] = [];
    let plain = "";
    let at = 0;
    for (const m of para.matchAll(MARKER)) {
      plain += para.slice(at, m.index);
      const text = m[2] ?? "";
      marks.push({ n: Number(m[1]), bare: m[2] === undefined, raw: [m.index, m.index + m[0].length], plain: [plain.length, plain.length + text.length] });
      plain += text;
      at = m.index + m[0].length;
    }
    plain += para.slice(at);
    const target = marks.find((k) => k.n === num);
    if (!target) continue;
    if (target.bare) return para.trim();

    // Sentence starts in the plain text, leaving out any that fall inside a marker.
    const starts = [0];
    for (const m of plain.matchAll(SENTENCE_END)) {
      if (plain[m.index] === "." && ABBREVIATION.test(plain.slice(Math.max(0, m.index - 6), m.index))) continue;
      const b = m.index + m[0].length;
      if (!marks.some((k) => b > k.plain[0] && b < k.plain[1])) starts.push(b);
    }
    let first = 0;
    while (first + 1 < starts.length && starts[first + 1] <= target.plain[0]) first += 1;
    let last = first;
    while (last + 1 < starts.length && starts[last + 1] < target.plain[1]) last += 1;
    const from = starts[Math.max(0, first - 1)];
    const to = last + 1 < starts.length ? starts[last + 1] : plain.length;

    // Back from a plain offset to the paragraph's own text.
    const raw = (b: number) => {
      let shift = 0;
      for (const k of marks) {
        if (k.plain[0] >= b) break;
        shift = k.raw[1] - k.plain[1];
      }
      return b + shift;
    };
    return para.slice(raw(from), to === plain.length ? para.length : raw(to)).trim();
  }
  return null;
}
