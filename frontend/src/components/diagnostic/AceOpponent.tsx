import { Lock, PencilLine } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import type { DiagnosticQuestion } from "../../diagnostics";
import { Ace } from "../Ace";

/**
 * Ace answering the same question as you, live, in "Can You Beat Ace?".
 * working: he mutters his thoughts (typed out) while a timer bar fills
 * hurry:   you answered first, so he rushes to lock in
 * locked:  "Ace locked in an answer!", card face down
 * revealed (after you answer): the card flips to his pick, with his working
 * Render it with key={question index} so each question starts fresh.
 */
type Stage = "working" | "hurry" | "locked" | "revealed";

const CHAR_MS = 32;
const LINE_PAUSE_MS = 650;
const LETTERS = "ABCD";

export function AceOpponent({
  q,
  answered,
  userCorrect,
  onRevealed,
}: {
  q: DiagnosticQuestion;
  answered: boolean;
  userCorrect: boolean;
  onRevealed: () => void;
}) {
  const thinkMs = q.aceMs ?? 4000;
  const thoughts = q.aceThoughts?.length ? q.aceThoughts : ["Reading the question…", "Working it out…"];
  const [stage, setStage] = useState<Stage>("working");
  const [elapsed, setElapsed] = useState(0);
  const revealed = useRef(false);

  // The clock while Ace works. He locks in when his time is up.
  useEffect(() => {
    if (stage !== "working") return;
    const start = performance.now() - elapsed;
    const id = setInterval(() => {
      const t = performance.now() - start;
      setElapsed(t);
      if (t >= thinkMs) setStage("locked");
    }, 40);
    return () => clearInterval(id);
    // `elapsed` only seeds the start time; re-running on every tick would reset the interval.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [stage, thinkMs]);

  // You answered: he hurries if he's still working, then his card flips.
  useEffect(() => {
    if (!answered) return;
    if (stage === "working") {
      setStage("hurry");
      return;
    }
    const t =
      stage === "hurry"
        ? setTimeout(() => setStage("locked"), 900)
        : stage === "locked"
          ? setTimeout(() => setStage("revealed"), 650)
          : undefined;
    return () => clearTimeout(t);
  }, [answered, stage]);

  useEffect(() => {
    if (stage === "revealed" && !revealed.current) {
      revealed.current = true;
      onRevealed();
    }
  }, [stage, onRevealed]);

  // Which thought lines are visible, and how much of the current one is typed.
  const lines: string[] = [];
  let t = stage === "working" ? elapsed : Infinity;
  for (const line of thoughts) {
    const typeMs = line.length * CHAR_MS;
    if (t <= 0) break;
    lines.push(t >= typeMs ? line : line.slice(0, Math.floor(t / CHAR_MS)));
    t -= typeMs + LINE_PAUSE_MS;
  }
  const typing = stage === "working" && lines.length > 0 && lines[lines.length - 1].length < thoughts[lines.length - 1].length;

  const aceCorrect = q.ace === q.answer;
  const progress = stage === "working" ? Math.min(1, elapsed / thinkMs) : 1;
  const mood = stage === "revealed" ? (aceCorrect ? "cheer" : "wave") : "think";

  const status =
    stage === "working" ? "Ace is working on it…"
    : stage === "hurry" ? "You're fast! Ace is locking in…"
    : stage === "locked" ? "Ace locked in an answer!"
    : `Ace picked ${LETTERS[q.ace ?? 0]}`;
  const verdict = aceCorrect
    ? userCorrect ? "You both got it." : "Ace got this one. Get the next!"
    : userCorrect ? "He fell for the trap. You didn't!" : "He fell for it too.";

  return (
    <aside className="card relative overflow-hidden p-4 sm:p-5" aria-label="Ace, your opponent">
      <div className="flex items-center gap-3">
        <Ace
          key={stage === "revealed" ? "done" : "work"}
          mood={mood}
          className={`w-14 shrink-0 sm:w-16 ${stage === "working" || stage === "hurry" ? "ace-scribble" : ""}`}
          label={status}
        />
        <div className="min-w-0 flex-1">
          <p className="text-xs font-semibold uppercase tracking-wide text-slate">Your opponent</p>
          <p
            key={stage}
            aria-live="polite"
            className={`pop flex items-center gap-1.5 font-display text-lg font-bold leading-tight ${stage === "locked" ? "text-blue-deep" : ""}`}
          >
            {(stage === "working" || stage === "hurry") && <PencilLine className="ace-pencil size-4 shrink-0" aria-hidden="true" />}
            {stage === "locked" && <Lock className="size-4 shrink-0" aria-hidden="true" />}
            {status}
          </p>
        </div>
        {/* His answer card: face down until you answer. */}
        <div className={`ace-card ${stage === "revealed" ? "is-open" : ""} ${stage === "locked" ? "is-locked" : ""}`} aria-hidden="true">
          <span className="ace-card-face ace-card-back">{stage === "locked" ? <Lock className="size-5" /> : "?"}</span>
          <span className={`ace-card-face ace-card-front ${aceCorrect ? "bg-green-600" : "bg-red-500"}`}>{LETTERS[q.ace ?? 0]}</span>
        </div>
      </div>

      {stage === "working" || stage === "hurry" ? (
        <>
          <div className="thought mt-3 min-h-[4.25rem] rounded-xl bg-sky px-3 py-2 font-medium italic text-navy">
            {lines.map((l, i) => (
              <p key={i} className={`text-sm leading-relaxed ${i < lines.length - 1 ? "text-slate" : ""}`}>
                {l}
                {i === lines.length - 1 && typing && <span className="caret" aria-hidden="true" />}
              </p>
            ))}
          </div>
          <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-slate-200" aria-hidden="true">
            <div
              className={`h-full rounded-full ${stage === "hurry" ? "bg-orange-500" : "bg-blue"}`}
              style={{ width: `${progress * 100}%`, transition: "width 40ms linear" }}
            />
          </div>
        </>
      ) : stage === "locked" ? (
        <p className="pop mt-3 rounded-xl border-2 border-dashed border-blue/40 px-3 py-3 text-sm text-slate">
          {answered ? "Flipping his card…" : "His answer is hidden until you answer. No pressure."}
        </p>
      ) : (
        <div className="pop mt-3 space-y-2">
          <p className="rounded-xl bg-sky px-3 py-2 text-sm italic leading-relaxed">“{q.aceWork ?? "Done!"}”</p>
          <p className={`text-sm font-semibold ${userCorrect && !aceCorrect ? "text-green-700" : "text-navy"}`}>{verdict}</p>
        </div>
      )}
    </aside>
  );
}
