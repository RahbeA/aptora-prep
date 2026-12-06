import { Check, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Ace, type AceHandle } from "../Ace";

const question = {
  label: "SAT Math · Algebra · Try it",
  difficulty: "Medium",
  prompt: "If 3x + 7 = 22, what is the value of 6x?",
  options: ["5", "15", "30", "44"],
  answer: 2,
  right: "3x = 15, so 6x is twice that: 30. No need to solve for x first.",
  wrong: "Try another. Hint: you don’t need x itself, only 6x.",
};

/** A single sample question. Wrong picks stay marked so the student can try again. */
export function TryQuestion() {
  const [picked, setPicked] = useState<number | null>(null);
  const [tries, setTries] = useState(0);
  const ace = useRef<AceHandle>(null);
  const correct = picked === question.answer;

  // Ace reacts to every pick, including a repeat of the same one.
  useEffect(() => {
    if (picked === null) return;
    ace.current?.play(correct ? "correct" : "incorrect");
  }, [picked, tries, correct]);

  return (
    <div className="card flex min-w-0 flex-[1_1_420px] flex-col gap-3.5 rounded-[18px]! p-6">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold text-slate">{question.label}</span>
        <span className="rounded-md bg-sky px-2 py-[3px] text-xs font-semibold text-blue-deep">{question.difficulty}</span>
      </div>
      <p id="try-prompt" className="font-display text-[21px] font-semibold leading-snug">{question.prompt}</p>
      <div className="grid grid-cols-2 gap-2.5" role="group" aria-labelledby="try-prompt">
        {question.options.map((text, i) => {
          const good = picked === i && correct;
          const bad = picked === i && !correct;
          return (
            <button
              key={text}
              type="button"
              aria-pressed={picked === i}
              onClick={() => {
                setPicked(i);
                setTries((t) => t + 1);
              }}
              className={`flex cursor-pointer items-center gap-2.5 rounded-xl border-[1.5px] p-3 text-left text-base font-semibold text-navy transition ${
                good ? "border-green-600 bg-green-50" : bad ? "border-red-400 bg-red-50" : "border-line bg-white hover:border-blue"
              }`}
            >
              <span
                className={`grid size-7 shrink-0 place-items-center rounded-full border-[1.5px] text-[13px] font-bold ${
                  good ? "border-green-600 bg-green-600 text-white" : bad ? "border-red-400 bg-red-500 text-white" : "border-line text-slate"
                }`}
              >
                {good ? <Check className="size-4" aria-label="Correct" /> : bad ? <X className="size-4" aria-label="Incorrect" /> : "ABCD"[i]}
              </span>
              {text}
            </button>
          );
        })}
      </div>
      {picked !== null && (
        <div className="pop flex items-start gap-3 rounded-xl bg-sky p-3.5" aria-live="polite">
          <Ace ref={ace} mood={correct ? "happy" : "encouraging"} track={false} name="sample" className="size-11 shrink-0" />
          <p className="text-sm leading-relaxed">
            <strong>{correct ? "Correct." : "Not quite."}</strong> {correct ? question.right : question.wrong}
          </p>
        </div>
      )}
    </div>
  );
}
