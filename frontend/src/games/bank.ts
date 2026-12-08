/** Practice bank questions for the quick games, with the starter sets as the fallback. */
import { useEffect, useState } from "react";
import { api } from "../lib/api";
import { LEVELS, shuffle, type Pair } from "./quick";
import type { Question } from "./types";

export type BankQuestion = Question & { level: "easy" | "medium" | "hard"; traps: Record<string, string> };

/** Null while loading. An error or a signed-out dev page gives an empty bank, so the starter set takes over. */
export function useBank(slug: string) {
  const [bank, setBank] = useState<BankQuestion[] | null>(null);
  useEffect(() => {
    let live = true;
    api<{ questions: BankQuestion[] }>(`learning/games/${slug}/bank/`).then(
      (r) => { if (live) setBank(r.questions); },
      () => { if (live) setBank([]); },
    );
    return () => { live = false; };
  }, [slug]);
  return bank;
}

/** A bank question as two options: the answer and one wrong choice, a trap-coded one when there is one. */
export function toPair(q: BankQuestion): Pair {
  const wrong = q.options.map((_, i) => i).filter((i) => i !== q.answer);
  const coded = wrong.filter((i) => q.traps[String(i)]);
  const other = shuffle(coded.length ? coded : wrong)[0];
  const right = Math.random() < 0.5 ? 0 : 1;
  const options = right === 0 ? [q.options[q.answer], q.options[other]] : [q.options[other], q.options[q.answer]];
  return { ask: "Pick the answer", text: q.text, options, answer: right, why: q.why };
}

/** Bank questions sorted into the sprint's level pools: easy, medium, hard, and hard again for Expert. */
export function sprintPools(starter: Question[][], bank: BankQuestion[]): Question[][] {
  const pools = starter.map((p) => [...p]);
  const hard = bank.filter((q) => q.level === "hard");
  for (const q of bank) {
    if (q.level === "easy") pools[0].push(q);
    else if (q.level === "medium") pools[1].push(q);
  }
  hard.forEach((q, i) => pools[i % 2 ? 3 : 2].push(q));
  return pools.slice(0, LEVELS.length).map((p) => shuffle(p));
}
