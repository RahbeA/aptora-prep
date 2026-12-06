import { Check, X } from "lucide-react";
import { useState } from "react";

export type Question = {
  tag: string;
  prompt: string;
  options: string[];
  answer: number;
  explain: string;
};

export const algebraQuestion: Question = {
  tag: "SAT Math, Algebra",
  prompt: "If 3x + 7 = 22, what is the value of 6x?",
  options: ["5", "15", "30", "44"],
  answer: 2,
  explain: "3x = 15, so 6x is twice that: 30. No need to solve for x first.",
};

export const grammarQuestion: Question = {
  tag: "ACT English, Grammar and Punctuation",
  prompt: "The team of researchers ___ publishing the results this spring.",
  options: ["are", "is", "were", "have been"],
  answer: 1,
  explain: "The subject is “team,” which is singular, so it takes “is.”",
};

/** A question the visitor can really answer. `onResult` lets Ace react. */
export function SampleQuestion({ q, onResult }: { q: Question; onResult?: (correct: boolean) => void }) {
  const [picked, setPicked] = useState<number | null>(null);
  const correct = picked === q.answer;
  return (
    <div>
      <p className="text-xs font-medium text-slate">{q.tag}</p>
      <p className="mt-1 font-display text-lg font-semibold leading-snug">{q.prompt}</p>
      <div className="mt-3 grid grid-cols-2 gap-2">
        {q.options.map((o, i) => {
          const isPicked = picked === i;
          const good = picked !== null && i === q.answer && (isPicked || correct);
          return (
            <button
              type="button"
              key={o}
              aria-pressed={isPicked}
              onClick={() => {
                setPicked(i);
                onResult?.(i === q.answer);
              }}
              className={`flex cursor-pointer items-center gap-2.5 rounded-xl border px-2.5 py-2 text-left text-sm font-medium transition ${
                good ? "border-green-600 bg-green-50" : isPicked ? "border-red-400 bg-red-50" : "border-line hover:border-blue hover:bg-sky"
              }`}
            >
              <span className={`grid size-6 shrink-0 place-items-center rounded-full border text-xs font-bold ${good ? "border-green-600 bg-green-600 text-white" : isPicked ? "border-red-500 bg-red-500 text-white" : "border-slate-300 text-slate"}`}>
                {good ? <Check className="size-3.5" /> : isPicked ? <X className="size-3.5" /> : "ABCD"[i]}
              </span>
              {o}
            </button>
          );
        })}
      </div>
      <div aria-live="polite">
        {picked !== null && (
          <p key={picked} className="pop mt-3 rounded-xl bg-sky p-3 text-sm leading-relaxed">
            <strong>{correct ? "Correct. " : "Not quite. Try another. "}</strong>
            {correct && q.explain}
          </p>
        )}
      </div>
    </div>
  );
}
