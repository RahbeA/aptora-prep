import { ArrowRight, Check, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import type { Diagnostic } from "../../diagnostics";
import { Ace } from "../Ace";

/**
 * The dramatic bit between the last question and the results:
 * 1. grading: each answer tile flips over, one by one, like a drumroll
 * 2. counting: the score ticks up from 0
 * 3. slam: the number lands with a flash and a confetti burst (and, in Beat Ace mode, the verdict stamp)
 * Reduced-motion users go straight to the final state.
 */
type Stage = "grading" | "counting" | "slam";

const TILE_MS = 170;
const COUNT_MS = 1300;

export function ScoreReveal({ d, picks, onDone }: { d: Diagnostic; picks: (number | null)[]; onDone: () => void }) {
  const total = d.questions.length;
  const results = d.questions.map((q, i) => picks[i] === q.answer);
  const score = results.filter(Boolean).length;
  const ace = d.questions.filter((q) => q.ace === q.answer).length;
  const pct = score / total;

  const reduced = typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const [stage, setStage] = useState<Stage>(reduced ? "slam" : "grading");
  const [flipped, setFlipped] = useState(reduced ? total : 0);
  const [shown, setShown] = useState(reduced ? score : 0);
  const button = useRef<HTMLButtonElement>(null);

  // Stage 1: flip the tiles one at a time.
  useEffect(() => {
    if (stage !== "grading") return;
    if (flipped >= total) {
      const t = setTimeout(() => setStage("counting"), 450);
      return () => clearTimeout(t);
    }
    const t = setTimeout(() => setFlipped((n) => n + 1), flipped === 0 ? 500 : TILE_MS);
    return () => clearTimeout(t);
  }, [stage, flipped, total]);

  // Stage 2: count up, slowing down at the end for suspense.
  useEffect(() => {
    if (stage !== "counting") return;
    let frame = 0;
    const start = performance.now();
    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / COUNT_MS);
      setShown(Math.round(score * (1 - Math.pow(1 - t, 3))));
      if (t < 1) frame = requestAnimationFrame(tick);
      else setStage("slam");
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [stage, score]);

  useEffect(() => {
    if (stage === "slam") button.current?.focus({ preventScroll: true });
  }, [stage]);

  const skip = () => {
    setFlipped(total);
    setShown(score);
    setStage("slam");
  };

  const win = d.versusAce ? score > ace : pct >= 0.6;
  const verdict = d.versusAce
    ? score > ace ? "You beat Ace!" : score === ace ? "It's a tie!" : "Ace wins this round"
    : pct === 1 ? "Perfect score!" : pct >= 0.8 ? "Crushed it!" : pct >= 0.6 ? "Nice work!" : pct >= 0.3 ? "Good start!" : "Now you know where to start";
  const slam = stage === "slam";

  return (
    <section
      className={`reveal relative isolate mx-auto flex min-h-[calc(100svh-8rem)] max-w-4xl flex-col items-center justify-center overflow-hidden rounded-3xl bg-navy px-5 py-10 text-center text-white ${slam && !reduced ? "reveal-shake" : ""}`}
      aria-labelledby="reveal-title"
    >
      {/* Spinning light rays behind the score, brighter once it lands. */}
      <div aria-hidden="true" className={`reveal-rays absolute left-1/2 top-1/2 -z-10 size-[150vmax] ${slam ? "opacity-100" : "opacity-30"}`} />
      {slam && !reduced && <div aria-hidden="true" className="reveal-flash absolute inset-0 -z-10 bg-white" />}
      {slam && !reduced && <Burst big={win} />}

      <Ace
        key={slam ? "slam" : "wait"}
        mood={slam ? (win ? "cheer" : "wave") : "think"}
        className="w-24 sm:w-28"
        label={slam ? "Ace reacting to your score" : "Ace grading your answers"}
      />

      <p id="reveal-title" className="mt-3 text-sm font-semibold uppercase tracking-[0.2em] text-blue-200">
        {stage === "grading" ? "Grading your answers" : stage === "counting" ? "Your score is" : "Final score"}
      </p>

      {/* The answer tiles, flipping over one by one. */}
      <ol className="mt-5 flex flex-wrap justify-center gap-1.5 sm:gap-2" aria-label="Your answers">
        {results.map((ok, i) => {
          const open = i < flipped;
          return (
            <li key={i} className={`reveal-tile ${open ? "is-open" : ""}`} aria-label={`Question ${i + 1}: ${open ? (ok ? "correct" : "incorrect") : "grading"}`}>
              <span className="reveal-tile-face reveal-tile-front">{i + 1}</span>
              <span className={`reveal-tile-face reveal-tile-back ${ok ? "bg-green-500" : "bg-red-500"}`}>
                {ok ? <Check className="size-5" aria-hidden="true" /> : <X className="size-5" aria-hidden="true" />}
              </span>
            </li>
          );
        })}
      </ol>

      {/* The number. */}
      <div className={`mt-6 font-display font-extrabold leading-none tabular-nums transition-opacity duration-300 ${stage === "grading" ? "opacity-0" : "opacity-100"}`} aria-live="polite">
        <span className={`inline-block text-[clamp(6rem,26vw,13rem)] ${slam && !reduced ? "reveal-slam" : ""} ${slam ? "text-white" : "text-blue-200"}`}>{shown}</span>
        <span className="text-[clamp(2.5rem,9vw,4.5rem)] text-blue-200">/{total}</span>
      </div>

      {d.versusAce && (
        <div className={`mt-4 flex items-center gap-4 font-display text-xl font-bold sm:text-2xl ${slam ? "reveal-rise" : "invisible"}`}>
          <span className="rounded-xl bg-white/10 px-4 py-2">You {score}</span>
          <span className="text-blue-200">vs</span>
          <span className="rounded-xl bg-white/10 px-4 py-2">Ace {ace}</span>
        </div>
      )}

      <p className={`mt-5 font-display text-4xl font-extrabold tracking-tight sm:text-6xl ${slam ? (d.versusAce ? "reveal-stamp" : "reveal-rise") : "invisible"} ${win ? "text-white" : "text-blue-100"}`}>
        {verdict}
      </p>

      <div className="mt-8 flex flex-col items-center gap-3">
        {slam ? (
          <button ref={button} type="button" onClick={onDone} className="btn btn-primary reveal-rise text-lg" style={{ animationDelay: "0.5s" }}>
            See my breakdown <ArrowRight className="size-5" aria-hidden="true" />
          </button>
        ) : (
          <button type="button" onClick={skip} className="text-sm font-semibold text-blue-200 underline-offset-4 hover:underline">
            Skip
          </button>
        )}
      </div>
    </section>
  );
}

/** A confetti burst from the middle of the screen. Bigger when they did well. */
function Burst({ big }: { big: boolean }) {
  const n = big ? 110 : 50;
  const colors = ["#3478f6", "#93c5fd", "#16a34a", "#facc15", "#f472b6", "#ffffff"];
  return (
    <div aria-hidden="true" className="pointer-events-none absolute left-1/2 top-[48%] z-10">
      {Array.from({ length: n }, (_, i) => {
        // Spread evenly around the circle with a bit of deterministic wobble.
        const angle = (i / n) * Math.PI * 2 + ((i * 7) % 5) * 0.09;
        const dist = (big ? 220 : 150) + ((i * 53) % 9) * (big ? 38 : 22);
        return (
          <i
            key={i}
            className="reveal-confetti"
            style={{
              ["--dx" as string]: `${Math.cos(angle) * dist}px`,
              ["--dy" as string]: `${Math.sin(angle) * dist - 120}px`,
              ["--r" as string]: `${((i * 97) % 720) - 360}deg`,
              background: colors[i % colors.length],
              width: i % 3 ? 9 : 6,
              height: i % 3 ? 14 : 6,
              borderRadius: i % 3 ? 2 : 999,
              animationDelay: `${(i % 6) * 25}ms`,
            }}
          />
        );
      })}
    </div>
  );
}
