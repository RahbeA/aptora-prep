import { BookOpen, Check, Flag, MessageCircle, RotateCcw, Timer as TimerIcon, X } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router";
import { Ace } from "../../components/Ace";
import { Guard } from "../../components/app/AppShell";
import { AnswerChoice, type ChoiceState } from "../../components/ds/controls";
import { CardSkeleton, ErrorState } from "../../components/ds/feedback";
import { DataTable } from "../../components/ds/table";
import { Rich, useTitle } from "../../components/learn/bits";
import { ApiError } from "../../lib/api";
import { useLoad } from "../../lib/courses";
import { usePrefs } from "../../lib/account";
import { loadSummary } from "../../lib/learning";
import { playSound } from "../../lib/sound";
import { mmss, practiceApi, type Finish, type Reveal, type Session, type SessionQuestion } from "../../lib/practice";
import { paths } from "../../routes";
import NotFound from "../NotFound";
import { useAskAce, useStartSession } from "./Practice";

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

type QState = { choice: number | null; text: string; submitted: boolean; correct?: boolean; reveal?: Reveal; retrying?: boolean };

function initial(q: SessionQuestion): QState {
  if (!q.answered) return { choice: null, text: "", submitted: false };
  return { choice: q.answered.choice, text: q.answered.text, submitted: true, correct: q.answered.correct, reveal: q.reveal };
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
  const hasAnswer = q.spr ? !!s.text.trim() : s.choice !== null;
  const showFeedback = s.submitted && !deferred && !s.retrying;
  const isRight = !!s.correct;
  const hideExplanation = isRight && prefs.explain === false && openExp !== i;

  const submit = async () => {
    if (!hasAnswer || busy) return;
    setBusy(true);
    setErr("");
    try {
      const r = await practiceApi.answer(session.id, { question: q.id, choice: q.spr ? null : s.choice, text: q.spr ? s.text.trim() : "", elapsed: take(), current: i });
      if ("saved" in r) set({ submitted: true });
      else {
        set({ submitted: true, retrying: false, correct: r.correct, reveal: r.reveal });
        playSound(r.correct ? "correct" : "wrong");
        if (r.first) setFirst((f) => f.map((x, k) => (k === i ? r.correct : x)));
      }
    } catch (e) {
      setErr(e instanceof ApiError ? e.message : "Couldn't save your answer. Try again.");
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

  const choiceState = (k: number): ChoiceState => {
    if (showFeedback && s.reveal?.answer === k) return "correct";
    if (showFeedback && s.choice === k && !isRight) return "incorrect";
    return s.choice === k ? "selected" : "default";
  };

  return (
    <div className="flex min-h-svh flex-col bg-white">
      <header className="sticky top-0 z-10 flex h-[60px] items-center gap-3.5 border-b border-line bg-white px-4">
        <Link to={session.mode === "review" ? paths.review : paths.practice} aria-label="End session"
          className="grid size-[38px] shrink-0 place-items-center rounded-[10px] border border-line text-slate-600"><X className="size-[18px]" aria-hidden="true" /></Link>
        <div className="flex min-w-0 flex-1 flex-col gap-[5px]">
          <span className="truncate text-[13px] font-semibold">{session.title} <span className="font-medium text-slate-400">· {N} question{N === 1 ? "" : "s"}</span></span>
          <div className="flex max-w-[360px] gap-1">
            {Q.map((_, k) => {
              const c = st[k].submitted ? (deferred ? "bg-blue" : first[k] ? "bg-green-600" : "bg-red-500") : k === i ? "bg-blue-deep" : "bg-line";
              return <button key={k} type="button" onClick={() => go(k)} aria-label={`Question ${k + 1}`} aria-current={k === i ? "step" : undefined}
                className={`h-1.5 flex-1 cursor-pointer rounded ${c} ${k === i ? "outline-2 outline-offset-2 outline-[#93c5fd]" : ""}`} />;
            })}
          </div>
        </div>
        {(left !== null || prefs.timer !== false) && (
          <span className={`flex items-center gap-1.5 text-sm font-semibold tabular-nums ${left !== null && left < 60 ? "text-red-600" : "text-slate-600"}`} role="timer" aria-label={left !== null ? "Time left" : "Time spent"}>
            <TimerIcon className="size-[17px]" aria-hidden="true" />{mmss(left ?? secs)}
          </span>
        )}
        <button type="button" onClick={toggleFlag} aria-pressed={flagged}
          className={`flex h-[38px] cursor-pointer items-center gap-1.5 rounded-[10px] border px-3 text-[13px] font-semibold ${flagged ? "border-streak bg-[#fffaf0] text-amber-700" : "border-line bg-white text-slate-600"}`}>
          <Flag className="size-[15px]" aria-hidden="true" /><span className="max-sm:sr-only">{flagged ? "Flagged" : "Flag"}</span>
        </button>
      </header>

      <main id="main" className="flex flex-1 flex-wrap items-stretch">
        {(q.passage || q.table) && (
          <section className="min-w-0 flex-[1_1_420px] border-line bg-[#fbfcfe] px-[clamp(20px,4vw,56px)] py-9 min-[900px]:border-r">
            {q.passage && <p className="max-w-[560px] whitespace-pre-line font-passage text-[19px] leading-[1.8] text-slate-800"><Rich text={q.passage} mark="bg-transparent underline decoration-2 underline-offset-4 px-0" /></p>}
            {q.table && <DataTable table={q.table} />}
          </section>
        )}
        <section className="flex min-w-0 flex-[1_1_460px] justify-center px-[clamp(20px,4vw,56px)] pb-[120px] pt-9">
          <div className="flex w-full max-w-[640px] flex-col gap-[18px]">
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <span className="font-bold text-blue-deep">Question {i + 1} of {N}</span><span className="text-slate-400">·</span><span className="text-slate">{q.tag}</span>
            </div>
            <p className={`whitespace-pre-line font-display text-[clamp(20px,2.2vw,24px)] font-semibold leading-[1.45] ${q.math ? "tabular-nums" : ""}`}>{q.prompt}</p>
            {q.spr ? (
              <label className="flex flex-col gap-2 text-[13px] font-semibold text-slate-600">
                Your answer
                <input value={s.text} onChange={(e) => set({ text: e.target.value })} disabled={(s.submitted && !s.retrying) || busy} inputMode="decimal" maxLength={12}
                  onKeyDown={(e) => e.key === "Enter" && void submit()}
                  className={`h-14 max-w-[220px] rounded-xl border-[1.5px] px-4 font-display text-[22px] font-bold outline-none focus:ring-4 focus:ring-blue/20 ${showFeedback ? (isRight ? "border-green-600 bg-green-50" : "border-red-400 bg-red-50") : "border-slate-300 bg-white focus:border-blue"}`} />
                <span className="font-medium text-slate-400">Enter a number, a fraction like 7/2, or a decimal.</span>
              </label>
            ) : (
              <div className="flex flex-col gap-2.5" role="radiogroup" aria-label="Answer choices">
                {q.choices.map((c, k) => (
                  <AnswerChoice key={k} letter={"ABCD"[k]} state={choiceState(k)} disabled={(s.submitted && !s.retrying) || busy} onClick={() => set({ choice: k })}>
                    <span className="text-[17px]">{c}</span>
                  </AnswerChoice>
                ))}
              </div>
            )}
            {s.submitted && deferred && <p className="rounded-xl bg-sky p-3.5 text-[15px] text-slate-700">Saved. You'll see answers and explanations when you finish.</p>}
            {showFeedback && s.reveal && (
              <div className={`overflow-hidden rounded-2xl border ${isRight ? "border-green-200" : "border-red-200"}`} aria-live="polite">
                <div className={`flex flex-wrap items-center gap-2.5 px-[18px] py-2.5 ${isRight ? "bg-green-50" : "bg-red-50"}`}>
                  <Ace mood={isRight ? "happy" : "encouraging"} intro={isRight ? "correct" : "incorrect"} track={false} className="size-10 shrink-0" />
                  <span className="font-display text-lg font-bold">{isRight ? "Correct" : "Incorrect"}</span>
                  <span className="ml-auto text-[13px] text-slate-600">Answer: <strong>{s.reveal.answer_label}</strong></span>
                </div>
                <div className="flex flex-col gap-3.5 p-[18px]">
                  {hideExplanation ? (
                    <button type="button" onClick={() => setOpenExp(i)} className="cursor-pointer self-start text-sm font-semibold text-blue-deep">Show explanation</button>
                  ) : (
                    <p className="leading-[1.7] text-slate-700">{s.reveal.explanation}</p>
                  )}
                  {!hideExplanation && s.reveal.wrongs.length > 0 && (
                    <div className="flex flex-col gap-2">
                      <span className="text-xs font-bold tracking-[0.06em] text-slate-400">WHY THE OTHERS ARE WRONG</span>
                      {s.reveal.wrongs.map((w) => <p key={w.label} className="text-sm leading-normal text-slate-600"><strong className="text-navy">{w.label}</strong> {w.text}</p>)}
                    </div>
                  )}
                  <div className="flex flex-wrap gap-2 border-t border-slate-100 pt-3 text-xs font-semibold">
                    <Link to={paths.skill(q.skill.slug)} className="rounded-[7px] bg-sky px-[9px] py-[5px]">Skill: {q.skill.name}</Link>
                    <span className="rounded-[7px] bg-slate-100 px-[9px] py-[5px] capitalize text-slate-600">{q.difficulty}</span>
                    {s.reveal.lesson && (
                      <Link to={paths.lesson(s.reveal.lesson.slug)} className="flex items-center gap-[5px] rounded-[7px] bg-slate-100 px-[9px] py-[5px] text-slate-600">
                        <BookOpen className="size-[13px]" aria-hidden="true" />{s.reveal.lesson.title}
                      </Link>
                    )}
                    <button type="button" onClick={() => ask(q.id)} className="flex cursor-pointer items-center gap-[5px] rounded-[7px] bg-navy px-[9px] py-[5px] text-white">
                      <MessageCircle className="size-[13px]" aria-hidden="true" />Ask Ace
                    </button>
                  </div>
                </div>
              </div>
            )}
            {err && <p className="text-sm text-red-600" role="alert">{err}</p>}
          </div>
        </section>
      </main>

      <footer className="sticky bottom-0 flex items-center justify-between gap-3 border-t border-line bg-white px-5 py-3">
        <button type="button" onClick={() => go(i - 1)} disabled={i === 0}
          className="min-h-[46px] cursor-pointer rounded-xl border border-line bg-white px-4 font-semibold text-navy disabled:cursor-default disabled:opacity-40">Previous</button>
        <div className="flex gap-2">
          {showFeedback && !isRight && (
            <button type="button" onClick={() => set({ retrying: true, choice: null, text: "" })} className="btn btn-secondary min-h-[46px]">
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

function Done({ session, result }: { session: Session; result: Finish }) {
  const { start, busy } = useStartSession();
  const [open, setOpen] = useState<number | null>(null);
  return (
    <main id="main" className="flex min-h-svh justify-center bg-white px-5 py-14">
      <div className="flex w-full max-w-[560px] flex-col items-center gap-[18px] text-center">
        <Ace mood={result.correct >= result.total / 2 ? "proud" : "encouraging"} intro="celebrate" className="size-[110px] shrink-0" />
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
              : result.answered ? "No misses this time." : "You didn't answer any questions in this session.",
          ].filter(Boolean).join(" ")}
        </p>
        {session.deferred || session.mode === "timed" ? (
          <ol className="flex w-full flex-col gap-2 text-left">
            {result.results.map((r, k) => (
              <li key={r.id} className="rounded-xl border border-line">
                <button type="button" onClick={() => setOpen(open === k ? null : k)} aria-expanded={open === k} className="flex w-full cursor-pointer items-center gap-3 p-3 text-left text-sm">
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
        ) : null}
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
