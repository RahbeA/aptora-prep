import { Check, Flag, RotateCcw, Timer as TimerIcon, X } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router";
import { Ace } from "../../components/Ace";
import { Guard } from "../../components/app/AppShell";
import { CardSkeleton, ErrorState } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { DesmosCalculator } from "../../components/learn/DesmosCalculator";
import { QuestionView } from "../../components/learn/questions/QuestionView";
import { kindFor } from "../../components/learn/questions/registry";
import { ApiError } from "../../lib/api";
import { useLoad } from "../../lib/courses";
import { usePrefs } from "../../lib/account";
import { loadSummary } from "../../lib/learning";
import { playSound } from "../../lib/sound";
import { mmss, practiceApi, type Confidence, type Finish, type QResponse, type Reveal, type Session, type SessionQuestion } from "../../lib/practice";
import { paths } from "../../routes";
import NotFound from "../NotFound";
import { useAskAce, useStartSession } from "./Practice";
import { FEATURE_TUTOR } from "../../lib/features";

export default function PracticeSessionPage() {
  return <Guard role="student">{() => <Loader />}</Guard>;
}

function Loader() {
  const { id } = useParams();
  const { data, error, notFound, reload } = useLoad(id ?? null, () => practiceApi.session(id!));
  useTitle(data?.title);
  if (notFound) return <NotFound />;
  if (error) return <div className="grid min-h-svh place-items-center p-6"><ErrorState title="Couldn't load this session" onRetry={reload} /></div>;
  if (!data) return <div className="mx-auto flex min-h-svh max-w-xl flex-col justify-center p-6"><CardSkeleton /></div>;
  return <Runner key={data.id} session={data} />;
}

/** One question's state. `value` is the answer in the server's response shape for its kind. */
type QState = { value: QResponse | null; conf: Confidence | null; submitted: boolean; correct?: boolean; reveal?: Reveal; retrying?: boolean; counted?: boolean };

function initial(q: SessionQuestion): QState {
  if (!q.answered) return { value: null, conf: null, submitted: false };
  return { value: q.answered.response, conf: null, submitted: true, correct: q.answered.correct, reveal: q.reveal, counted: true };
}

function Runner({ session }: { session: Session }) {
  const Q = session.questions;
  const N = Q.length;
  const deferred = session.deferred;
  const [i, setI] = useState(Math.min(session.current, N - 1));
  const [st, setSt] = useState<QState[]>(() => Q.map(initial));
  const [first, setFirst] = useState<(boolean | undefined)[]>(() => Q.map((q) => q.answered?.correct));
  const [flags, setFlags] = useState<number[]>(session.flagged);
  const [secs, setSecs] = useState(session.seconds);
  const [busy, setBusy] = useState(false);
  const prefs = usePrefs();
  const [openExp, setOpenExp] = useState<number | null>(null);
  const [err, setErr] = useState("");
  const [done, setDone] = useState<Finish | null>(null);
  const last = useRef(Date.now());
  const take = useCallback(() => {
    const now = Date.now();
    const s = document.visibilityState === "visible" ? Math.round((now - last.current) / 1000) : 0;
    last.current = now;
    return s;
  }, []);
  const ask = useAskAce();

  const finish = useCallback(async () => {
    setBusy(true);
    try {
      const f = await practiceApi.finish(session.id, take());
      setDone(f);
      void loadSummary(true);
      window.scrollTo({ top: 0 });
    } catch {
      setErr("Couldn't finish. Check your connection and try again.");
    } finally {
      setBusy(false);
    }
  }, [session.id, take]);

  // Clock: counts up, or down for timed sets. Pauses while the tab is hidden.
  useEffect(() => {
    if (done) return;
    const t = setInterval(() => document.visibilityState === "visible" && setSecs((s) => s + 1), 1000);
    return () => clearInterval(t);
  }, [done]);
  const left = session.time_limit ? session.time_limit - secs : null;
  useEffect(() => {
    if (left !== null && left <= 0 && !done && !busy) void finish();
  }, [left, done, busy, finish]);
  useEffect(() => {
    if (session.finished && !done) void finish();
  }, [session.finished, done, finish]);

  if (done) return <Done session={session} result={done} />;

  const q = Q[i];
  const s = st[i];
  const set = (patch: Partial<QState>) => setSt((all) => all.map((x, k) => (k === i ? { ...x, ...patch } : x)));
  const hasAnswer = kindFor(q.kind).ready(s.value, q);
  const showFeedback = s.submitted && !deferred && !s.retrying;
  const isRight = !!s.correct;
  const hideExplanation = isRight && prefs.explain === false && openExp !== i;

  const submit = async () => {
    if (!hasAnswer || busy) return;
    setBusy(true);
    setErr("");
    try {
      const r = await practiceApi.answer(session.id, { question: q.id, response: s.value!, ...(s.conf ? { confidence: s.conf } : {}), elapsed: take(), current: i });
      if ("saved" in r) set({ submitted: true });
      else {
        set({ submitted: true, retrying: false, correct: r.correct, reveal: r.reveal, counted: r.first });
        playSound(r.correct ? "correct" : "wrong");
        if (r.first) setFirst((f) => f.map((x, k) => (k === i ? r.correct : x)));
      }
    } catch (e) {
      setErr(e instanceof ApiError && e.status >= 400 && e.status < 500 ? e.message : "Couldn't save your answer. Check your connection.");
    } finally {
      setBusy(false);
    }
  };
  const go = (k: number) => setI(Math.max(0, Math.min(N - 1, k)));
  const flagged = flags.includes(q.id);
  const toggleFlag = () => {
    const on = !flagged;
    setFlags((f) => (on ? [...f, q.id] : f.filter((x) => x !== q.id)));
    void practiceApi.flag(session.id, q.id, on);
  };
  const answeredAll = st.every((x) => x.submitted);
  const lastQ = i === N - 1;
  const primary = !s.submitted || s.retrying
    ? { label: deferred ? "Save answer" : "Submit answer", go: submit, disabled: !hasAnswer }
    : lastQ || (deferred && answeredAll)
      ? { label: "Finish session", go: finish, disabled: false }
      : { label: "Next question", go: () => go(i + 1), disabled: false };

  return (
    <div className="flex min-h-svh flex-col bg-white">
      <header className="sticky top-0 z-10 flex h-[60px] items-center gap-3.5 border-b border-line bg-white px-4">
        <Link to={session.mastery?.lesson ? `/app/lessons/${session.mastery.lesson}` : session.mode === "review" ? paths.review : paths.practice} aria-label="End session"
          className="grid size-[38px] shrink-0 place-items-center rounded-[10px] border border-line text-slate-600"><X className="size-[18px]" aria-hidden="true" /></Link>
        <div className="flex min-w-0 flex-1 flex-col gap-[5px]">
          <span className="truncate text-[13px] font-semibold">{session.title} <span className="font-medium text-slate">· {N} question{N === 1 ? "" : "s"}</span></span>
          <div className="flex max-w-[360px] gap-1">
            {Q.map((_, k) => {
              const c = st[k].submitted ? (deferred ? "bg-blue" : first[k] ? "bg-green-600" : "bg-red-500") : k === i ? "bg-blue-deep" : "bg-line";
              return <button key={k} type="button" onClick={() => go(k)} aria-label={`Question ${k + 1}`} aria-current={k === i ? "step" : undefined}
                className={`h-1.5 flex-1 cursor-pointer rounded ${c} ${k === i ? "outline-2 outline-offset-2 outline-[#93c5fd]" : ""}`} />;
            })}
          </div>
        </div>
        {(left !== null || (prefs.timer !== false && !session.mastery)) && (
          <span className={`flex items-center gap-1.5 text-sm font-semibold tabular-nums ${left !== null && left < 60 ? "text-red-600" : "text-slate-600"}`} role="timer" aria-label={left !== null ? "Time left" : "Time spent"}>
            <TimerIcon className="size-[17px]" aria-hidden="true" />{mmss(left ?? secs)}
          </span>
        )}
        {Q.some((x) => x.math) && <DesmosCalculator storageKey={`aptora:desmos:practice:${session.id}`} hidden={!q.math} />}
        <button type="button" onClick={toggleFlag} aria-pressed={flagged}
          className={`flex h-[38px] cursor-pointer items-center gap-1.5 rounded-[10px] border px-3 text-[13px] font-semibold ${flagged ? "border-streak bg-[#fffaf0] text-amber-700" : "border-line bg-white text-slate-600"}`}>
          <Flag className="size-[15px]" aria-hidden="true" /><span className="max-sm:sr-only">{flagged ? "Flagged" : "Flag"}</span>
        </button>
      </header>

      <main id="main" className="flex flex-1 flex-col pb-[100px]">
        <QuestionView key={q.id} split q={q} position={`Question ${i + 1} of ${N}${session.mastery ? ` · You need ${session.mastery.need} right to pass` : ""}`}
          value={s.value} onChange={(v) => { set({ value: v }); setErr(""); }}
          confidence={s.conf} onConfidence={(c) => set({ conf: c })}
          reveal={showFeedback && s.reveal ? s.reveal : null} counted={s.counted} busy={busy}
          error={err} onRetry={err ? () => void submit() : undefined}
          savedNote={s.submitted && deferred ? <p className="rounded-xl bg-sky p-3.5 text-[15px] text-slate-700">Saved. You'll see answers and explanations when you finish.</p> : undefined}
          onAsk={session.mastery || !FEATURE_TUTOR ? undefined : () => ask(q.id)} onSubmit={s.submitted ? undefined : () => void submit()} hideExplanation={hideExplanation} onShowExplanation={() => setOpenExp(i)} />
      </main>

      <footer className="sticky bottom-0 flex items-center justify-between gap-3 border-t border-line bg-white px-5 py-3">
        <button type="button" onClick={() => go(i - 1)} disabled={i === 0}
          className="min-h-[46px] cursor-pointer rounded-xl border border-line bg-white px-4 font-semibold text-navy disabled:cursor-default disabled:opacity-40">Previous</button>
        <div className="flex gap-2">
          {showFeedback && !isRight && (
            <button type="button" onClick={() => set({ retrying: true, value: null, conf: null })} className="btn btn-secondary min-h-[46px]">
              <RotateCcw className="size-[15px]" aria-hidden="true" />Retry
            </button>
          )}
          {deferred && !lastQ && s.submitted && !answeredAll && (
            <button type="button" onClick={finish} className="btn btn-secondary min-h-[46px]">Finish now</button>
          )}
          <button type="button" onClick={primary.go} disabled={primary.disabled || busy} aria-busy={busy} className="btn btn-primary min-h-[46px] px-6">{primary.label}</button>
        </div>
      </footer>
    </div>
  );
}

function Answers({ result }: { result: Finish }) {
  const [open, setOpen] = useState<number | null>(null);
  return (
    <ol className="flex w-full flex-col gap-2 text-left">
      {result.results.map((r, k) => (
        <li key={r.id} className="rounded-xl border border-line">
          <button type="button" onClick={() => setOpen(open === k ? null : k)} aria-expanded={open === k} className="flex min-h-11 w-full cursor-pointer items-center gap-3 p-3 text-left text-sm">
            <span className={`grid size-6 shrink-0 place-items-center rounded-full text-white ${r.correct ? "bg-green-600" : r.correct === false ? "bg-red-500" : "bg-slate-300"}`}>
              {r.correct ? <Check className="size-3.5" aria-label="Correct" /> : <X className="size-3.5" aria-label={r.correct === false ? "Incorrect" : "Not answered"} />}
            </span>
            <span className="min-w-0 flex-1 truncate">{k + 1}. {r.prompt}</span>
          </button>
          {open === k && r.reveal && (
            <div className="flex flex-col gap-1.5 border-t border-slate-100 p-3 text-sm text-slate-700">
              <span>You: <strong>{r.reveal.yours}</strong> · Answer: <strong>{r.reveal.answer_label}</strong></span>
              <span>{r.reveal.explanation}</span>
            </div>
          )}
        </li>
      ))}
    </ol>
  );
}

/** A mastery check's result: pass or not yet, by skill, with the skills' current levels and what to review. */
function MasteryDone({ result }: { result: Finish }) {
  const m = result.mastery!;
  const { start, busy } = useStartSession();
  const [show, setShow] = useState(false);
  const levelTone = ["bg-slate-100 text-slate-700", "bg-sky text-blue-deep", "bg-blue-100 text-blue-800", "bg-green-100 text-green-800"];
  return (
    <main id="main" className="flex min-h-svh justify-center bg-canvas px-4 py-10 sm:py-14">
      <div className="flex w-full max-w-[640px] flex-col gap-4">
        <div className="flex flex-col items-center gap-2 rounded-2xl border border-line bg-white p-6 text-center">
          <Ace skin="student" mood={m.passed ? "proud" : "encouraging"} intro={m.passed ? "celebrate" : undefined} className="size-[96px] shrink-0" />
          <p className={`flex items-center gap-1.5 text-[15px] font-bold ${m.passed ? "text-green-700" : "text-amber-800"}`} aria-live="polite">
            {m.passed ? <Check className="size-[18px]" aria-hidden="true" /> : <RotateCcw className="size-[18px]" aria-hidden="true" />}{m.passed ? "Passed" : "Not there yet"}
          </p>
          <h1 className="font-display text-4xl font-extrabold tabular-nums">{m.right} of {m.total}</h1>
          <p className="text-[15px] text-slate-600">right · you need {m.need} to pass</p>
          <p className="max-w-[440px] text-[15px] text-slate-600" data-testid="mastery-next">
            {m.passed
              ? "You did this with no hints. Nice work."
              : "That's okay, and it costs nothing. Look back at the worked examples in the lesson, then try the check again."}
          </p>
          {m.lesson && <Link to={`/app/lessons/${m.lesson}?after=check`} className="btn btn-primary mt-1 min-h-[50px] px-[22px]" data-testid="mastery-back">Back to lesson</Link>}
        </div>
        <section className="flex flex-col gap-2 rounded-2xl border border-line bg-white p-4 sm:p-5">
          <h2 className="font-display text-lg font-bold">Skills</h2>
          <ul className="flex flex-col divide-y divide-line">
            {m.skills.map((sk) => (
              <li key={sk.slug} className="flex min-h-12 flex-wrap items-center justify-between gap-2 py-2 text-[15px]">
                <Link to={`/app/skills/${sk.slug}`} className="font-semibold text-navy underline-offset-2 hover:underline">{sk.name}</Link>
                <span className="flex items-center gap-2">
                  <span className="text-[14px] tabular-nums text-slate-600">{sk.right} of {sk.total} right</span>
                  {m.passed && <span className={`rounded-full px-2.5 py-0.5 text-[13px] font-bold ${levelTone[sk.level] ?? levelTone[0]}`}>{sk.level_name}</span>}
                </span>
              </li>
            ))}
          </ul>
          {m.passed && <p className="text-[14px] text-slate-600">Each level shows how well you know a skill so far: Familiar, then Proficient, then Mastered. Getting medium and hard practice questions right moves you up.</p>}
        </section>
        {m.review.length > 0 && (
          <section className="flex flex-col gap-2 rounded-2xl border border-line bg-white p-4 sm:p-5">
            <h2 className="font-display text-lg font-bold">What to review</h2>
            <ul className="flex flex-col gap-2">
              {m.review.map((l) => (
                <li key={l.slug}>
                  <Link to={`/app/lessons/${l.slug}`} className="flex min-h-12 items-center justify-between gap-3 rounded-xl border border-line px-3.5 py-2 text-[15px] hover:bg-canvas">
                    <span className="font-semibold">{l.title}</span><span className="text-[13px] text-slate-500">Lesson · {l.minutes} min</span>
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        )}
        <div className="flex flex-wrap gap-2.5">
          {!m.passed && m.weakest && (
            <button type="button" disabled={busy} onClick={() => start({ mode: "skill", skill: m.weakest! })} className="btn btn-secondary min-h-[50px] px-5">Practice what you missed most</button>
          )}
          <button type="button" onClick={() => setShow(!show)} aria-expanded={show} className="btn btn-secondary min-h-[50px] px-5">{show ? "Hide my answers" : "See my answers"}</button>
        </div>
        {show && <Answers result={result} />}
      </div>
    </main>
  );
}

function Done({ session, result }: { session: Session; result: Finish }) {
  const { start, busy } = useStartSession();
  if (result.mastery) return <MasteryDone result={result} />;
  return (
    <main id="main" className="flex min-h-svh justify-center bg-white px-5 py-14">
      <div className="flex w-full max-w-[560px] flex-col items-center gap-[18px] text-center">
        <Ace skin="student" mood={result.correct >= result.total / 2 ? "proud" : "encouraging"} intro="celebrate" className="size-[110px] shrink-0" />
        <h1 className="text-4xl font-extrabold">Session complete</h1>
        <div className="flex w-full gap-2.5">
          {[["Correct", `${result.correct} / ${result.total}`], ["Time", mmss(result.seconds)], ["Flagged", String(result.flagged)]].map(([l, v]) => (
            <div key={l} className="flex-1 rounded-[14px] border border-line p-4">
              <p className="text-xs text-slate">{l}</p>
              <p className="mt-1 font-display text-[28px] font-extrabold tabular-nums">{v}</p>
            </div>
          ))}
        </div>
        {result.bonus_xp > 0 && <span className="rounded-xl bg-[#fffaf0] px-3.5 py-2.5 text-sm font-semibold text-amber-700">+{result.bonus_xp} XP for today's question</span>}
        <p className="leading-relaxed text-slate-600">
          {[
            result.answered < result.total && result.answered > 0 ? `You answered ${result.answered} of ${result.total}.` : "",
            result.missed ? `${result.missed} missed question${result.missed === 1 ? " was" : "s were"} added to Mistake review. Get each right twice, on different days, to clear it.`
              : result.answered ? (session.mode === "review"
                ? "No misses this time. Each one you got right today is a step closer to cleared: right twice, on different days, clears it. Anything still open comes back tomorrow."
                : "No misses this time.") : "You didn't answer any questions in this session.",
          ].filter(Boolean).join(" ")}
        </p>
        {session.deferred || session.mode === "timed" ? <Answers result={result} /> : null}
        <div className="flex flex-wrap justify-center gap-2.5">
          {result.missed ? (
            <Link to={paths.review} className="btn btn-primary min-h-[50px] px-[22px]">Review mistakes</Link>
          ) : (
            <button type="button" disabled={busy} onClick={() => start({ mode: "pick" })} className="btn btn-primary min-h-[50px] px-[22px]">Practice more</button>
          )}
          <Link to={paths.dashboard} className="btn btn-secondary min-h-[50px] px-5">Back to dashboard</Link>
        </div>
      </div>
    </main>
  );
}
