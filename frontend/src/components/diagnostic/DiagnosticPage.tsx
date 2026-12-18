import { ArrowRight, Check, Clock, Flame, RotateCcw, Trophy, X } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { diagnostics, type Diagnostic, type DiagnosticQuestion } from "../../diagnostics";
import type { Table } from "../../diagnostics/types";
import { track } from "../../lib/analytics";
import { recordContentSource } from "../../lib/source";
import { paths } from "../../routes";
import { Ace, type AceMood } from "../Ace";
import { PageShell } from "../PageShell";
import { WaitlistForm } from "../waitlist/WaitlistForm";
import { AceOpponent } from "./AceOpponent";
import { subjectIcons } from "./DiagnosticCards";
import { ScoreReveal } from "./ScoreReveal";

type Phase = "intro" | "quiz" | "reveal" | "results";
const LETTERS = "ABCD";

export function DiagnosticPage({ d }: { d: Diagnostic }) {
  const [phase, setPhase] = useState<Phase>("intro");
  const [index, setIndex] = useState(0);
  const [picks, setPicks] = useState<(number | null)[]>(() => d.questions.map(() => null));
  const top = useRef<HTMLDivElement>(null);

  const scrollUp = () => top.current?.scrollIntoView({ block: "start", behavior: "smooth" });

  function start() {
    setPicks(d.questions.map(() => null));
    setIndex(0);
    setPhase("quiz");
    track("diagnostic_start", { content: d.sourceKey });
    scrollUp();
  }

  function next() {
    if (index < d.questions.length - 1) {
      setIndex(index + 1);
    } else {
      const score = picks.filter((p, i) => p === d.questions[i].answer).length;
      recordContentSource(d.sourceKey, `${score}/${d.questions.length}`);
      track("diagnostic_complete", { content: d.sourceKey, score: String(score) });
      setPhase("reveal");
    }
    scrollUp();
  }

  return (
    <PageShell back={{ href: paths.diagnostics, label: "All diagnostics" }}>
      <div ref={top} className="sheet min-h-[70svh] scroll-mt-16 bg-gradient-to-b from-white to-sky">
        <div className="wrap py-8 sm:py-12">
          {phase === "intro" && <Intro d={d} onStart={start} />}
          {phase === "quiz" && (
            <Quiz
              d={d}
              index={index}
              picks={picks}
              onPick={(choice) => setPicks((prev) => prev.map((p, i) => (i === index && p === null ? choice : p)))}
              onNext={next}
            />
          )}
          {phase === "reveal" && (
            <ScoreReveal
              d={d}
              picks={picks}
              onDone={() => {
                setPhase("results");
                scrollUp();
              }}
            />
          )}
          {phase === "results" && <Results d={d} picks={picks} onRetake={start} />}
        </div>
      </div>
    </PageShell>
  );
}

function Intro({ d, onStart }: { d: Diagnostic; onStart: () => void }) {
  const Icon = subjectIcons[d.slug];
  return (
    <section className="rise mx-auto max-w-2xl text-center" aria-labelledby="diag-title">
      <Ace mood={d.versusAce ? "wave" : "think"} className="mx-auto w-28 sm:w-32" />
      <p className="mt-3 inline-flex items-center gap-1.5 rounded-lg bg-white px-3 py-1 text-sm font-medium text-blue-deep shadow-sm">
        {Icon && <Icon className="size-4" aria-hidden="true" />} Free {d.subject} diagnostic
      </p>
      <h1 id="diag-title" className="mt-4 text-4xl font-extrabold leading-[1.05] tracking-[-0.02em] sm:text-6xl">
        {d.title}
      </h1>
      <p className="lead mx-auto mt-4 max-w-xl">{d.blurb}</p>
      <div className="card mx-auto mt-8 max-w-md p-5 text-left">
        <p className="flex items-center gap-2 text-sm font-semibold text-slate">
          <Clock className="size-4" aria-hidden="true" /> {d.questions.length} questions · about {d.minutes} minutes
        </p>
        <ul className="mt-3 space-y-2">
          {d.rules.map((r) => (
            <li key={r} className="flex gap-2 text-sm leading-relaxed">
              <Check className="mt-0.5 size-4 shrink-0 text-green-600" aria-hidden="true" /> {r}
            </li>
          ))}
        </ul>
        {d.versusAce && (
          <p className="mt-4 rounded-xl bg-sky p-3 text-sm">
            <strong>Ace's score to beat: {aceScore(d)}/{d.questions.length}.</strong> He's quick, but he falls for traps.
          </p>
        )}
      </div>
      <button type="button" onClick={onStart} className="btn btn-primary mt-8 w-full max-w-xs text-lg">
        {d.versusAce ? "Challenge Ace" : "Start the diagnostic"} <ArrowRight className="size-5" aria-hidden="true" />
      </button>
    </section>
  );
}

const aceScore = (d: Diagnostic) => d.questions.filter((q) => q.ace === q.answer).length;

function Quiz({
  d,
  index,
  picks,
  onPick,
  onNext,
}: {
  d: Diagnostic;
  index: number;
  picks: (number | null)[];
  onPick: (choice: number) => void;
  onNext: () => void;
}) {
  const q = d.questions[index];
  const picked = picks[index];
  const answered = picked !== null;
  const last = index === d.questions.length - 1;
  const nextButton = useRef<HTMLButtonElement>(null);

  const score = picks.filter((p, i) => p === d.questions[i].answer).length;
  // Ace's card for this question is face down until he reveals it.
  const [aceRevealed, setAceRevealed] = useState(-1);
  const aceShown = d.versusAce && aceRevealed === index;
  const onAceRevealed = useCallback(() => setAceRevealed(index), [index]);
  const aceSoFar = d.versusAce ? d.questions.slice(0, aceShown ? index + 1 : index).filter((x) => x.ace === x.answer).length : 0;
  let streak = 0;
  for (let i = answered ? index : index - 1; i >= 0 && picks[i] === d.questions[i].answer; i--) streak++;

  // Keys 1-4 or A-D answer; Enter moves on.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey || (e.target as HTMLElement)?.tagName === "INPUT") return;
      const k = e.key.toUpperCase();
      const choice = "1234".includes(k) ? Number(k) - 1 : LETTERS.indexOf(k);
      if (!answered && choice >= 0 && choice < q.options.length && k.length === 1) onPick(choice);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [answered, q, onPick]);

  useEffect(() => {
    if (answered) nextButton.current?.focus({ preventScroll: true });
  }, [answered]);

  const passage = q.passage ? d.passages?.[q.passage] : undefined;
  const correct = picked === q.answer;
  
  return (
    <section aria-label={`${d.title}, question ${index + 1} of ${d.questions.length}`} className="mx-auto max-w-6xl">
      <div className={`mx-auto ${d.versusAce ? "max-w-5xl" : "max-w-3xl"}`}>
        <div className="flex items-center justify-between gap-3 text-sm font-semibold">
          <span>
            Question {index + 1} <span className="text-slate">of {d.questions.length}</span>
          </span>
          <span className="flex items-center gap-3">
            {streak >= 2 && (
              <span className="pop flex items-center gap-1 rounded-lg bg-orange-50 px-2 py-0.5 text-orange-600" key={streak}>
                <Flame className="size-4" aria-hidden="true" /> {streak} streak
              </span>
            )}
            {d.versusAce ? (
              <span className="rounded-lg bg-white px-2 py-0.5 shadow-sm">
                You {score} · Ace {aceSoFar}
              </span>
            ) : (
              <span className="text-slate">{score} correct</span>
            )}
          </span>
        </div>
        <div className="mt-2 flex gap-1" aria-hidden="true">
          {d.questions.map((x, i) => (
            <span
              key={i}
              className={`h-2 flex-1 rounded-full transition-colors ${
                picks[i] === null ? (i === index ? "bg-blue/50" : "bg-slate-200") : picks[i] === x.answer ? "bg-green-500" : "bg-red-400"
              }`}
            />
          ))}
        </div>
      </div>

      <div
        className={`mt-6 grid items-start gap-6 ${passage ? "lg:grid-cols-[1fr_1fr]" : d.versusAce ? "mx-auto max-w-5xl lg:grid-cols-[1fr_20rem]" : "mx-auto max-w-3xl"}`}
      >
        {d.versusAce && (
          <div className="lg:sticky lg:top-20 lg:order-last">
            <AceOpponent key={index} q={q} answered={answered} userCorrect={correct} onRevealed={onAceRevealed} />
          </div>
        )}
        {passage && (
          <article className="card p-5 sm:p-7 lg:sticky lg:top-20 lg:max-h-[calc(100svh-6rem)] lg:overflow-auto" aria-label={passage.title}>
            <h2 className="font-display text-lg font-bold">{passage.title}</h2>
            <div className="mt-3 space-y-3 text-[0.98rem] leading-relaxed">
              {passage.text.map((p) => (
                <p key={p.slice(0, 24)}>{p}</p>
              ))}
            </div>
          </article>
        )}

        <div key={index} className="card pop p-5 sm:p-7">
          {q.table && <DataTable table={q.table} />}
          <p className="text-xs font-semibold uppercase tracking-wide text-blue-deep">{q.topic}</p>
          <h2 className="mt-1.5 font-display text-xl font-semibold leading-snug sm:text-2xl">{q.prompt}</h2>

          <div className="mt-5 grid gap-2.5" role="group" aria-label="Answer choices">
            {q.options.map((o, i) => (
              <Option key={o} q={q} i={i} text={o} picked={picked} versusAce={aceShown} onPick={onPick} />
            ))}
          </div>

          <div aria-live="polite">
            {answered && (
              <div className="pop mt-5 space-y-3">
                <p className="rounded-xl bg-sky p-4 text-sm leading-relaxed">
                  <strong>{correct ? "Correct. " : `Not quite. The answer is ${LETTERS[q.answer]}. `}</strong>
                  {q.explain}
                </p>
                <button ref={nextButton} type="button" onClick={onNext} className="btn btn-primary w-full sm:w-auto">
                  {last ? "See my results" : "Next question"} <ArrowRight className="size-5" aria-hidden="true" />
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}

function Option({
  q,
  i,
  text,
  picked,
  versusAce,
  onPick,
}: {
  q: DiagnosticQuestion;
  i: number;
  text: string;
  picked: number | null;
  versusAce?: boolean;
  onPick: (i: number) => void;
}) {
  const answered = picked !== null;
  const isAnswer = i === q.answer;
  const isPicked = picked === i;
  const state = !answered ? "idle" : isAnswer ? "right" : isPicked ? "wrong" : "dim";
  return (
    <button
      type="button"
      disabled={answered}
      aria-pressed={isPicked}
      onClick={() => onPick(i)}
      className={`relative flex min-h-13 items-center gap-3 rounded-xl border px-3 py-2.5 text-left font-medium transition ${
        state === "idle"
          ? "cursor-pointer border-line bg-white hover:border-blue hover:bg-sky"
          : state === "right"
            ? "border-green-600 bg-green-50"
            : state === "wrong"
              ? "border-red-400 bg-red-50"
              : "border-line bg-white opacity-60"
      }`}
    >
      <span
        className={`grid size-7 shrink-0 place-items-center rounded-full border text-xs font-bold ${
          state === "right" ? "border-green-600 bg-green-600 text-white" : state === "wrong" ? "border-red-500 bg-red-500 text-white" : "border-slate-300 text-slate"
        }`}
      >
        {state === "right" ? <Check className="size-4" /> : state === "wrong" ? <X className="size-4" /> : LETTERS[i]}
      </span>
      <span className="flex-1">{text}</span>
      {versusAce && answered && q.ace === i && (
        <span className="rounded-md bg-blue-deep px-1.5 py-0.5 text-[0.7rem] font-semibold text-white">Ace</span>
      )}
      {isPicked && <span className="sr-only">(your answer{isAnswer ? ", correct" : ", incorrect"})</span>}
      {answered && isAnswer && !isPicked && <span className="sr-only">(correct answer)</span>}
    </button>
  );
}

function DataTable({ table }: { table: Table }) {
  return (
    <figure className="mb-5 overflow-hidden rounded-xl border border-line">
      <figcaption className="bg-sky px-3 py-2 text-xs font-semibold text-navy">{table.caption}</figcaption>
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-line">
            {table.headers.map((h) => (
              <th key={h} scope="col" className="px-3 py-2 text-left font-semibold">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {table.rows.map((r) => (
            <tr key={r.join()} className="border-b border-line last:border-0">
              {r.map((c, j) => (
                <td key={j} className="px-3 py-1.5 tabular-nums">
                  {c}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </figure>
  );
}

function verdict(d: Diagnostic, score: number): { mood: AceMood; headline: string; body: string } {
  const total = d.questions.length;
  if (d.versusAce) {
    const ace = aceScore(d);
    if (score > ace) return { mood: "cheer", headline: "You beat Ace!", body: `${score} to ${ace}. You dodged traps that caught him. Now imagine doing that on test day.` };
    if (score === ace) return { mood: "wave", headline: "It's a tie!", body: `${score} to ${ace}. Dead even. A few trap-spotting habits would put you over the top.` };
    return { mood: "think", headline: "Ace wins this round.", body: `${ace} to ${score}. These traps are designed to fool you, and now you know what they look like.` };
  }
  const pct = score / total;
  if (pct >= 0.9) return { mood: "cheer", headline: "Outstanding.", body: "You're already strong here. Targeted practice on the hardest question types is what moves you from great to top scores." };
  if (pct >= 0.6) return { mood: "cheer", headline: "Solid foundation.", body: "You know most of this. Your misses point to a couple of specific skills, which is exactly what a focused plan fixes fast." };
  if (pct >= 0.3) return { mood: "wave", headline: "Good start.", body: "You've got some of the rules down. The breakdown below shows where a few focused lessons would gain you the most points." };
  return { mood: "think", headline: "Now you know where to start.", body: "That's what a diagnostic is for. Every skill below can be learned, one step at a time." };
}

function Results({ d, picks, onRetake }: { d: Diagnostic; picks: (number | null)[]; onRetake: () => void }) {
  const total = d.questions.length;
  const score = picks.filter((p, i) => p === d.questions[i].answer).length;
  const v = verdict(d, score);

  const skills = [...new Set(d.questions.map((q) => q.skill))].map((skill) => {
    const qs = d.questions.map((q, i) => ({ q, i })).filter(({ q }) => q.skill === skill);
    const right = qs.filter(({ q, i }) => picks[i] === q.answer).length;
    return { skill, right, total: qs.length, pct: Math.round((right / qs.length) * 100) };
  });
  const weakest = [...skills].sort((a, b) => a.pct - b.pct)[0];
  // Topics they missed, for the "your plan would start with" list.
  const missed = [...new Set(d.questions.filter((q, i) => picks[i] !== q.answer).map((q) => q.topic))];
  const others = diagnostics.filter((x) => x.slug !== d.slug);

  return (
    <section className="mx-auto max-w-5xl" aria-labelledby="results-title">
      <div className="grid items-start gap-6 lg:grid-cols-[1fr_1.1fr]">
        <div className="card rise relative overflow-hidden p-6 text-center sm:p-8">
          <div aria-hidden="true" className="results-glow absolute -top-24 left-1/2 -z-0 size-72 -translate-x-1/2 rounded-full" />
          <div className="relative">
            <p className="text-sm font-semibold uppercase tracking-wide text-blue-deep">{d.title} results</p>
            <ScoreRing score={score} total={total} />
            <h1 id="results-title" className="mt-4 text-4xl font-extrabold tracking-tight sm:text-5xl">
              {v.headline}
            </h1>
            {d.versusAce && (
              <p className="mt-2 inline-flex items-center gap-1.5 rounded-full bg-amber-50 px-3 py-1 font-semibold text-amber-800">
                <Trophy className="size-4 text-amber-500" aria-hidden="true" /> You {score} · Ace {aceScore(d)}
              </p>
            )}
            <p className="mx-auto mt-3 max-w-sm text-slate">{v.body}</p>
          </div>

          <ul className="relative mt-7 space-y-2.5 text-left">
            {skills.map((s, i) => {
              const level = s.pct >= 80 ? "strong" : s.pct >= 50 ? "mid" : "focus";
              const chip = { strong: "Strong", mid: "Getting there", focus: "Focus here" }[level];
              const tone = {
                strong: { chip: "bg-green-100 text-green-800", bar: "bg-green-500" },
                mid: { chip: "bg-amber-100 text-amber-800", bar: "bg-amber-400" },
                focus: { chip: "bg-rose-100 text-rose-700", bar: "bg-rose-400" },
              }[level];
              return (
                <li key={s.skill} className="rise rounded-xl border border-line bg-white p-3" style={{ animationDelay: `${300 + i * 140}ms` }}>
                  <div className="flex items-center justify-between gap-2 text-sm">
                    <span className="font-semibold">{s.skill}</span>
                    <span className="flex items-center gap-2">
                      <span className={`rounded-full px-2 py-0.5 text-xs font-semibold ${tone.chip}`}>{chip}</span>
                      <span className="w-8 text-right text-xs font-bold tabular-nums text-slate">
                        {s.right}/{s.total}
                      </span>
                    </span>
                  </div>
                  <div className="mt-2 h-2.5 overflow-hidden rounded-full bg-slate-100">
                    <div
                      className={`skill-fill h-full rounded-full ${tone.bar}`}
                      style={{ ["--w" as string]: `${Math.max(s.pct, 4)}%`, animationDelay: `${450 + i * 140}ms` }}
                    />
                  </div>
                </li>
              );
            })}
          </ul>
        </div>

        <div className="rise relative overflow-hidden rounded-3xl bg-navy p-6 text-white sm:p-8" style={{ animationDelay: "250ms" }}>
          <div aria-hidden="true" className="reveal-rays absolute left-full top-0 -z-0 size-[60rem] opacity-60" />
          <h2 className="relative text-3xl font-extrabold leading-tight sm:text-4xl">
            {weakest.pct < 100 ? `Want to turn ${weakest.skill.toLowerCase()} into a strength?` : "Want to keep this momentum going?"}
          </h2>
          <p className="relative mt-3 leading-relaxed text-slate-300">
            Aptora's ACT and SAT courses build a study plan from results like these, then give you targeted practice until the weak spots are gone.
            Join the waitlist for early access.
          </p>
          {missed.length > 0 && (
            <div className="relative mt-5">
              <p className="text-xs font-bold uppercase tracking-[0.12em] text-blue-200">Your plan would start with</p>
              <ol className="mt-2 space-y-1.5">
                {missed.slice(0, 3).map((topic, i) => (
                  <li key={topic} className="rise flex items-center gap-2.5 rounded-xl bg-white/10 px-3 py-2 text-sm" style={{ animationDelay: `${700 + i * 120}ms` }}>
                    <span className="grid size-6 shrink-0 place-items-center rounded-full bg-blue text-xs font-bold">{i + 1}</span>
                    {topic}
                  </li>
                ))}
              </ol>
            </div>
          )}
          <div className="relative mt-6 rounded-2xl bg-white p-5 text-navy sm:p-6">
            <WaitlistForm
              location={`diagnostic_${d.slug}_results`}
              submitLabel="Get Early Access"
              source={{ content: d.sourceKey, score: `${score}/${total}` }}
            />
          </div>
        </div>
      </div>

      <details className="card mt-6 p-5 sm:p-6">
        <summary className="cursor-pointer font-display text-lg font-semibold">Review your answers</summary>
        <ol className="mt-4 divide-y divide-line">
          {d.questions.map((q, i) => {
            const ok = picks[i] === q.answer;
            return (
              <li key={i} className="flex gap-3 py-3 text-sm">
                <span className={`mt-0.5 grid size-6 shrink-0 place-items-center rounded-full text-white ${ok ? "bg-green-600" : "bg-red-500"}`}>
                  {ok ? <Check className="size-3.5" aria-label="Correct" /> : <X className="size-3.5" aria-label="Incorrect" />}
                </span>
                <div>
                  <p className="font-medium">
                    {i + 1}. {q.prompt}
                  </p>
                  <p className="mt-1 text-slate">
                    {!ok && picks[i] !== null && <>You picked {LETTERS[picks[i]!]}. </>}
                    Answer: {LETTERS[q.answer]}, {q.options[q.answer]}. {q.explain}
                  </p>
                </div>
              </li>
            );
          })}
        </ol>
      </details>

      <div className="mt-8 flex flex-col items-center gap-4 text-center">
        <button type="button" onClick={onRetake} className="inline-flex items-center gap-1.5 text-sm font-semibold text-blue-deep hover:underline">
          <RotateCcw className="size-4" aria-hidden="true" /> Retake this diagnostic
        </button>
        <p className="text-sm text-slate">Try another subject:</p>
        <div className="flex flex-wrap justify-center gap-2">
          {others.map((o) => (
            <a key={o.slug} href={paths.diagnostic(o.slug)} className="btn btn-secondary min-h-10! text-sm!">
              {o.title}
            </a>
          ))}
        </div>
      </div>
    </section>
  );
}

/** The score as a ring that fills up while the number counts. */
function ScoreRing({ score, total }: { score: number; total: number }) {
  const [shown, setShown] = useState(0);
  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return setShown(score);
    let frame = 0;
    const start = performance.now();
    const tick = (now: number) => {
      const t = Math.min(1, (now - start - 250) / 1100);
      if (t > 0) setShown(Math.round(score * (1 - Math.pow(1 - t, 3))));
      if (t < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [score]);
  const r = 58;
  const c = 2 * Math.PI * r;
  const pct = total ? score / total : 0;
  const color = pct >= 0.8 ? "#16a34a" : pct >= 0.5 ? "#3478f6" : pct > 0 ? "#f59e0b" : "#f43f5e";
  return (
    <div className="relative mx-auto mt-4 size-44">
      <svg viewBox="0 0 140 140" className="size-full -rotate-90" aria-hidden="true">
        <circle cx="70" cy="70" r={r} fill="none" stroke="#e2e8f0" strokeWidth="12" />
        <circle
          className="score-ring"
          cx="70"
          cy="70"
          r={r}
          fill="none"
          stroke={color}
          strokeWidth="12"
          strokeLinecap="round"
          strokeDasharray={c}
          style={{ ["--from" as string]: `${c}`, ["--to" as string]: `${c * (1 - Math.max(pct, 0.02))}` }}
        />
      </svg>
      <div className="absolute inset-0 grid place-items-center">
        <p className="font-display font-extrabold leading-none tabular-nums">
          <span className="text-6xl">{shown}</span>
          <span className="text-2xl text-slate">/{total}</span>
        </p>
      </div>
      <Ace mood={pct >= 0.6 ? "cheer" : "wave"} className="absolute -bottom-3 -right-6 w-16" label="Ace" />
    </div>
  );
}
