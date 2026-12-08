import { matchAll, type When } from "./num.ts";

export const TAGS = ["claim", "evidence", "transition"] as const;
export type Tag = (typeof TAGS)[number];
export type Segment = { t: string; tag?: Tag | null; note?: string };
export type Marks = Record<number, Tag>;

export const PASSAGE: Segment[] = [
  { t: "The city should run more buses on weekends.", tag: "claim" },
  { t: "Last spring, weekend riders waited an average of 34 minutes, twice the weekday wait.", tag: "evidence" },
  { t: "For example,", tag: "transition" },
  { t: "a nurse on the Sunday shift left home at 5 a.m. to arrive by 7.", tag: "evidence" },
  { t: "Of course,", tag: "transition" },
  { t: "every added route costs money.", note: "“Every added route costs money” is the other side's point, not evidence for the claim." },
  { t: "Even so,", tag: "transition" },
  { t: "a three-month test on Route 8 raised weekend ridership by 22 percent.", tag: "evidence" },
];

/** Tapping with a tool marks a piece; tapping it again with the same tool clears it. */
export function toggle(m: Marks, i: number, tool: Tag): Marks {
  const n = { ...m };
  if (n[i] === tool) delete n[i];
  else n[i] = tool;
  return n;
}

export function score(seg: Segment[], m: Marks) {
  const found = (k: Tag) => seg.filter((s, i) => s.tag === k && m[i] === k).length;
  const total = (k: Tag) => seg.filter((s) => s.tag === k).length;
  const wrong = Object.keys(m).map(Number).filter((i) => (seg[i]?.tag ?? null) !== m[i]);
  const left = seg.filter((s, i) => s.tag && m[i] !== s.tag).length;
  return { found, total, wrong, left, all: !left && !wrong.length };
}

/** Goals count only once the student checks: before that nothing is marked right or wrong. */
export function annotateReport(seg: Segment[], m: Marks, checked: boolean) {
  const s = score(seg, m);
  const full = (k: Tag) => checked && s.found(k) === s.total(k);
  return { claim: full("claim"), evidence: full("evidence"), transition: full("transition"), all: checked && s.all };
}

export const annotateTest = (when: When, seg: Segment[], m: Marks, checked: boolean) => matchAll(when, annotateReport(seg, m, checked));
