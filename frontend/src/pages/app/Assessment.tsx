import { DataTable } from "../../components/ds/table";
import { Prose } from "../../components/ds/prose";
import { Bookmark, Check, ChevronDown, ChevronUp } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { Link, Navigate, useNavigate, useParams } from "react-router";
import { Guard } from "../../components/app/AppShell";
import { Dialog, ErrorState, OfflineBanner } from "../../components/ds/feedback";
import { DesmosCalculator } from "../../components/learn/DesmosCalculator";
import { ChoiceList, HighlightablePassage, useTestTools, type Range3 } from "../../components/learn/testTools";
import { createTabOrder } from "../../components/learn/testTools.math.ts";
import { ApiError } from "../../lib/api";
import type { User } from "../../lib/auth";
import { learning, loadSummary, type Runner } from "../../lib/learning";
import { paths } from "../../routes";

const mmss = (s: number) => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
/** "12 minutes", or "10 minutes 30 seconds" when time and a half leaves half a minute. */
const duration = (s: number) => `${Math.floor(s / 60)} minutes${s % 60 ? ` ${s % 60} seconds` : ""}`;

export default function Assessment() {
  return <Guard role="student" allowUnboarded>{(user) => <AssessmentLoader user={user} />}</Guard>;
}

function AssessmentLoader({ user }: { user: User }) {
  const { id } = useParams();
  const [runner, setRunner] = useState<Runner | null>(null);
  const [error, setError] = useState("");
  const load = useCallback(() => {
    learning.attempt(id!).then(setRunner, (e) => setError(e instanceof ApiError && e.status === 404 ? "This test doesn't exist." : "We couldn't load this test."));
  }, [id]);
  useEffect(load, [load]);
  if (error) return <div className="mx-auto max-w-md p-8"><ErrorState title={error} body="Your saved answers are safe." onRetry={() => location.reload()} /></div>;
  if (!runner) return <div className="grid min-h-svh place-items-center text-slate" role="status">Loading test…</div>;
  if (runner.status === "submitted") return <Navigate to={`/app/results/${runner.id}`} replace />;
  if (runner.exam === "act") return <Navigate to={paths.actDiagnostic} replace />;
  // Each adaptive module is a fresh runner: its own questions, clock and review page.
  return <TestRunner key={runner.module?.code ?? "all"} runner={runner} user={user} onNextModule={load} />;
}

type Confirm = null | "submit" | "exit";

const HIDE_TIMER_KEY = "aptora:hide-test-timer";

function TestRunner({ runner, user, onNextModule }: { runner: Runner; user: User; onNextModule: () => void }) {
  const nav = useNavigate();
  const qs = runner.questions;
  const n = qs.length;
  const mod = runner.module;
  const moreModules = !!mod && !mod.last;
  const [i, setI] = useState(Math.min(runner.current, n - 1));
  // current === n is saved while on the review page, so a reload lands back there.
  // An adaptive module opens on its intro screen; its clock starts when the student presses Start.
  const [view, setView] = useState<"intro" | "q" | "break" | "review" | "done">(
    mod && !mod.started ? "intro" : runner.current >= n ? "review" : "q",
  );
  const [answers, setAnswers] = useState<Record<string, number | string>>(runner.answers);
  const [marked, setMarked] = useState<number[]>(runner.marked);
  const [timeLeft, setTimeLeft] = useState(runner.time_left);
  // The clock counts down to a deadline rather than a second per tick, so a throttled tab can't drift. For an
  // adaptive module the server owns the clock: each save answers with its time left, and the deadline follows it.
  const deadline = useRef(Date.now() + runner.time_left * 1000);
  const setServerTime = (left: number) => {
    deadline.current = Date.now() + left * 1000;
    setTimeLeft(left);
  };
  const [showTime, setShowTimeState] = useState(() => localStorage.getItem(HIDE_TIMER_KEY) !== "1");
  const setShowTime = (on: boolean) => {
    setShowTimeState(on);
    if (on) localStorage.removeItem(HIDE_TIMER_KEY);
    else localStorage.setItem(HIDE_TIMER_KEY, "1");
  };
  const [navOpen, setNavOpen] = useState(false);
  const [confirm, setConfirm] = useState<Confirm>(null);
  const [busy, setBusy] = useState(false);
  const [saveError, setSaveError] = useState(false);
  const [timeUp, setTimeUp] = useState(false);
  const [toolError, setToolError] = useState("");

  // Eliminations and highlights (adaptive SAT only), kept on the server like the ACT runner's.
  const sendTool = useCallback((u: Parameters<typeof learning.attemptTools>[1], signal: AbortSignal) => learning.attemptTools(runner.id, u, signal), [runner.id]);
  const reloadTools = useCallback(() => learning.attempt(runner.id).then((r) => r.tools), [runner.id]);
  const { tools, update: updateTool } = useTestTools(runner.tools, sendTool, setToolError, reloadTools);
  // Math modules: each question keeps its own calculator graph, saved on the server (tab + counter order).
  const graphs = useRef<Record<string, unknown>>({ ...(runner.graphs ?? {}) });
  const [graphOrder] = useState(createTabOrder);
  const onGraph = useCallback((tag: string, graph: unknown) => {
    const qid = Number(tag);
    if (!qid || !qs.some((x) => x.id === qid)) return;
    graphs.current[tag] = graph;
    return learning.attemptGraph(runner.id, qid, graph, { tab: graphOrder.tab, seq: graphOrder.next() });
  }, [runner.id, qs, graphOrder]);
  const navRef = useRef<HTMLDivElement>(null);
  const navToggleRef = useRef<HTMLButtonElement>(null);
  const choiceRefs = useRef<(HTMLButtonElement | null)[]>([]);

  // Everything the autosave needs, kept current without re-subscribing timers.
  const live = useRef({ answers, marked, i: view === "review" ? n : i, timeLeft, lastSave: Date.now() });
  live.current = { ...live.current, answers, marked, i: view === "review" ? n : i, timeLeft };

  const save = useCallback(async () => {
    const now = Date.now();
    const elapsed = Math.round((now - live.current.lastSave) / 1000);
    live.current.lastSave = now;
    try {
      // An adaptive module's clock is the server's, so it isn't sent.
      const res = await learning.save(runner.id, { answers: live.current.answers, marked: live.current.marked, current: live.current.i,
        ...(mod ? {} : { time_left: live.current.timeLeft }), elapsed });
      if (mod && typeof res.time_left === "number") setServerTime(res.time_left);
      setSaveError(false);
    } catch (e) {
      // 409: the module's time ran out on the server (it was submitted with the saved answers), or the sitting
      // is already graded. Reloading shows the next module's intro or the results.
      if (mod && e instanceof ApiError && e.status === 409) onNextModule();
      else setSaveError(true);
    }
  }, [runner.id, mod, onNextModule]); // eslint-disable-line react-hooks/exhaustive-deps

  // Autosave shortly after any change, plus a heartbeat every 30s (also records study time).
  useEffect(() => {
    if (view === "done" || view === "intro") return;
    const t = setTimeout(save, 800);
    return () => clearTimeout(t);
  }, [answers, marked, i, view, save]);
  useEffect(() => {
    if (view === "done" || view === "intro") return;
    const t = setInterval(save, 30_000);
    const onHide = () => document.visibilityState === "hidden" && save();
    document.addEventListener("visibilitychange", onHide);
    return () => { clearInterval(t); document.removeEventListener("visibilitychange", onHide); };
  }, [save, view]);

  const submit = useCallback(async () => {
    setBusy(true);
    await save();
    try {
      const res = await learning.submit(runner.id, runner.module?.code);
      setConfirm(null);
      if (!res.done) {
        // The next module was opened (easier or harder, depending on this one). Load it.
        onNextModule();
        return;
      }
      await loadSummary(true);
      setView("done");
    } catch {
      setSaveError(true);
    }
    setBusy(false);
  }, [runner.id, save, onNextModule]);

  const start = async () => {
    setServerTime(runner.time_left);
    setView("q");
    try {
      const res = await learning.save(runner.id, { begin: true });
      if (typeof res.time_left === "number") setServerTime(res.time_left);
    } catch {
      setSaveError(true);
    }
  };

  // Clock. At zero the test (or the open module) submits itself. The server also submits an adaptive module
  // on its own once the time (plus a short grace) is up, the next time the sitting is opened or saved.
  useEffect(() => {
    if (view === "done" || view === "intro") return;
    const tick = () => setTimeLeft(Math.max(0, Math.ceil((deadline.current - Date.now()) / 1000)));
    tick();
    const t = setInterval(tick, 250);
    document.addEventListener("visibilitychange", tick);
    return () => { clearInterval(t); document.removeEventListener("visibilitychange", tick); };
  }, [view]);
  useEffect(() => {
    if (timeLeft === 0 && view !== "done" && !timeUp) {
      setTimeUp(true);
      void submit();
    }
  }, [timeLeft, view, timeUp, submit]);

  useEffect(() => {
    const el = document.documentElement;
    el.style.scrollbarGutter = "stable";
    return () => { el.style.scrollbarGutter = ""; };
  }, []);

  const q = qs[i];
  const eliminated = tools.eliminated[String(q.id)] || [];
  const answered = qs.filter((x) => answers[x.id] !== undefined).length;
  const isMarked = marked.includes(q.id);
  const typeAnswer = (text: string) =>
    setAnswers((a) => {
      const next = { ...a };
      if (text.trim()) next[q.id] = text;
      else delete next[q.id];
      return next;
    });
  const pick = (k: number) =>
    setAnswers((a) => {
      const next = { ...a };
      if (next[q.id] === k) delete next[q.id];
      else next[q.id] = k;
      return next;
    });
  const choose = (k: number) => setAnswers((a) => ({ ...a, [q.id]: k }));
  const focusedChoice = () => choiceRefs.current.findIndex((el) => el && el === document.activeElement);

  // Radio group keys: Up/Down move the selection (and focus) between choices, wrapping at the ends.
  // Left/Right stay as previous/next question.
  const onChoiceKey = (e: React.KeyboardEvent) => {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    e.preventDefault();
    const count = q.choices.length;
    if (!count) return;
    const cur = answers[q.id];
    const from = focusedChoice() >= 0 ? focusedChoice() : typeof cur === "number" ? cur : -1;
    const to = (from + (e.key === "ArrowDown" ? 1 : -1) + count) % count;
    choose(to);
    choiceRefs.current[to]?.focus();
  };

  // Keyboard: A–D choose an answer, arrows move between questions.
  useEffect(() => {
    if (view !== "q") return;
    const onKey = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLElement && ["INPUT", "SELECT", "TEXTAREA"].includes(e.target.tagName)) return;
      if (e.metaKey || e.ctrlKey || e.altKey || confirm) return;
      const k = "abcd".indexOf(e.key.toLowerCase());
      if (k >= 0 && k < q.choices.length) {
        if (mod && eliminated.includes(k)) updateTool({ tool: "eliminated", question: q.id, choices: eliminated.filter((x) => x !== k) });
        pick(k);
        // Keep keyboard focus on the choice that was just picked, so focus and selection never split.
        if (focusedChoice() >= 0) choiceRefs.current[k]?.focus();
      }
      if (e.key === "ArrowRight") goNext();
      if (e.key === "ArrowLeft") goBack();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  // The question menu closes on Escape, on a click outside it, and whenever the question or view changes.
  useEffect(() => setNavOpen(false), [i, view]);
  useEffect(() => {
    if (!navOpen) return;
    const onDown = (e: PointerEvent) => {
      if (!navRef.current?.contains(e.target as Node)) setNavOpen(false);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      setNavOpen(false);
      navToggleRef.current?.focus();
    };
    document.addEventListener("pointerdown", onDown);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("pointerdown", onDown);
      document.removeEventListener("keydown", onKey);
    };
  }, [navOpen]);

  // Crossing from one section to the next goes through a short break screen.
  const sectionEnds = i < n - 1 && qs[i + 1].section !== q.section;
  const goNext = () => {
    if (view === "review") return setConfirm("submit");
    if (view === "break") return setView("q"), setI(i + 1);
    if (i === n - 1) return setView("review");
    if (sectionEnds) return setView("break");
    setI(i + 1);
  };
  const goBack = () => (view === "review" ? (setView("q"), setI(n - 1)) : view === "break" ? setView("q") : i > 0 && setI(i - 1));
  const sections = [...new Set(qs.map((x) => x.section))];
  const blank = qs.flatMap((x, k) => (answers[x.id] === undefined ? [k + 1] : []));
  const markedNums = qs.flatMap((x, k) => (marked.includes(x.id) ? [k + 1] : []));
  const list = (ns: number[]) => (ns.length > 8 ? `${ns.slice(0, 8).join(", ")} and ${ns.length - 8} more` : ns.join(", "));
  const go = (k: number) => { setI(k); setView("q"); setNavOpen(false); };

  const cells = (size: "sm" | "lg", section: string) =>
    qs.map((x, k) => {
      if (x.section !== section) return null;
      const done = answers[x.id] !== undefined;
      const here = k === i && view === "q";
      return (
        <button
          key={x.id}
          type="button"
          onClick={() => go(k)}
          aria-label={`Question ${k + 1}${done ? ", answered" : ", unanswered"}${marked.includes(x.id) ? ", marked for review" : ""}`}
          className={`relative cursor-pointer font-bold ${size === "lg" ? "size-12 rounded-lg text-[15px]" : "h-[38px] rounded-[7px] text-sm"} ${
            done ? "bg-navy text-white" : "bg-white text-navy"
          } ${here ? "border-2 border-blue-deep" : done ? "border border-navy" : "border-[1.5px] border-dashed border-slate-400"}`}
        >
          {k + 1}
          {marked.includes(x.id) && <Bookmark className="absolute -right-[5px] -top-1.5 size-3.5 fill-red-600 text-red-600" aria-hidden="true" />}
        </button>
      );
    });
  const grid = (size: "sm" | "lg") =>
    sections.map((sec) => (
      <div key={sec} className="flex w-full flex-col gap-2">
        <span className={`text-xs font-bold tracking-[0.06em] text-slate ${size === "lg" ? "text-left" : ""}`}>{sec.toUpperCase()}</span>
        <div className={size === "lg" ? "flex flex-wrap gap-2.5" : "grid grid-cols-6 gap-2"}>{cells(size, sec)}</div>
      </div>
    ));
  const legend = (
    <div className="flex flex-wrap justify-center gap-x-4 gap-y-1.5 text-[12px] text-slate-600">
      <span className="flex items-center gap-1.5"><span className="size-3 rounded-[3px] bg-navy" />Answered</span>
      <span className="flex items-center gap-1.5"><span className="size-3 rounded-[3px] border-[1.5px] border-dashed border-slate-400" />Unanswered</span>
      <span className="flex items-center gap-1.5"><span className="size-3 rounded-[3px] border-2 border-blue-deep" />Current</span>
      <span className="flex items-center gap-1.5"><Bookmark className="size-3 fill-red-600 text-red-600" aria-hidden="true" />Marked</span>
    </div>
  );

  const hasPassage = !!(q.passage || q.table);
  const started = view !== "intro" && view !== "done";
  const where = mod ? mod.title : view === "review" ? "Review" : view === "break" ? "Break" : q.section;

  return (
    <div className="flex min-h-svh flex-col bg-white">
      <header className="sticky top-0 z-10 flex h-16 items-center justify-between gap-3 border-b-2 border-navy bg-white px-5">
        <div className="flex min-w-0 flex-col">
          <h1 className="truncate font-display text-base font-bold">
            {runner.exam_label}<span className="hidden sm:inline"> diagnostic</span>
            {view !== "done" && <> · {where}</>}
          </h1>
          {view !== "done" && <span className="text-xs text-slate">{saveError ? <span className="text-red-600">Not saved. Retrying…</span> : "Answers save automatically"}</span>}
        </div>
        {view !== "done" && (<>
        {/* A calculator is allowed on Math and never on Reading and Writing. Without a key it hides itself. */}
        {mod?.calculator && started && (
          <DesmosCalculator storageKey={`aptora:desmos:sat-dx:${runner.id}`} tag={String(q.id)} graph={graphs.current[String(q.id)]} onGraph={onGraph} />
        )}
        <div className={`flex flex-col items-center ${view === "intro" ? "invisible" : ""}`}>
          <span
            role="timer"
            aria-label={`${Math.floor(timeLeft / 60)} minutes left`}
            className={`font-display text-[22px] font-extrabold tabular-nums ${timeLeft < 120 ? "text-red-600" : "text-navy"} ${showTime ? "" : "invisible"}`}
          >
            {mmss(timeLeft)}
          </span>
          <button type="button" onClick={() => setShowTime(!showTime)} className="cursor-pointer rounded-full border border-slate-300 bg-white px-2.5 py-0.5 text-[11px] font-semibold text-slate-600">
            {showTime ? "Hide" : "Show"}
          </button>
        </div>
        <button type="button" onClick={() => setConfirm("exit")} className="h-9 shrink-0 cursor-pointer whitespace-nowrap rounded-[9px] border border-line bg-white px-3 text-[13px] font-semibold text-slate-600 hover:border-slate-300">
          <span className="sm:hidden">Exit</span><span className="hidden sm:inline">Save and exit</span>
        </button>
        </>)}
      </header>
      <OfflineBanner />
      {toolError && <p className="bg-amber-50 px-5 py-2 text-sm text-amber-800" role="status">{toolError}</p>}

      {view === "q" && (
        <main id="main" className="flex flex-1 flex-wrap">
          {hasPassage && (
            <section aria-label="Passage" className="min-w-0 flex-[1_1_420px] border-line px-[clamp(20px,4vw,56px)] py-8 md:border-r">
              {q.passage && mod && q.passage_ref ? (
                <HighlightablePassage passageRef={q.passage_ref} ranges={tools.highlights[q.passage_ref] || []}
                  onChange={(ranges: Range3[]) => updateTool({ tool: "highlights", passage: q.passage_ref!, ranges })}>
                  <Prose text={q.passage} paras className="max-w-[560px] font-passage text-lg leading-[1.85] text-slate-800" />
                </HighlightablePassage>
              ) : q.passage && <Prose text={q.passage} className="max-w-[560px] font-passage text-lg leading-[1.85] text-slate-800" />}
              {q.table && <DataTable table={q.table} caption={q.table.caption} />}
            </section>
          )}
          <section aria-label="Question" className={`min-w-0 flex-[1_1_420px] px-[clamp(20px,4vw,56px)] pb-32 pt-8 ${hasPassage ? "" : "flex justify-center"}`}>
            <div className="flex w-full max-w-[560px] flex-col gap-[18px]">
              <div className="flex items-center gap-2.5 rounded-lg bg-slate-100 py-1.5 pl-3 pr-1.5">
                <span className="rounded-[5px] bg-navy px-[9px] py-[3px] text-[13px] font-bold text-white">{i + 1}</span>
                <span className="flex-1" />
                <button
                  type="button"
                  aria-pressed={isMarked}
                  onClick={() => setMarked((m) => (isMarked ? m.filter((x) => x !== q.id) : [...m, q.id]))}
                  className={`flex cursor-pointer items-center gap-1.5 rounded-md px-2.5 py-1.5 text-[13px] font-semibold ${isMarked ? "bg-red-100 text-red-600" : "text-slate-600 hover:bg-white"}`}
                >
                  <Bookmark className={`size-3.5 ${isMarked ? "fill-red-600" : ""}`} aria-hidden="true" />
                  {isMarked ? "Marked for review" : "Mark for review"}
                </button>
              </div>
              <Prose id={`prompt-${q.id}`} text={q.prompt} className={`text-[17px] font-medium leading-relaxed ${q.math ? "tabular-nums" : ""}`} />
              {q.spr && (
                <div className="flex flex-col gap-2">
                  <label htmlFor={`spr-${q.id}`} className="text-sm font-semibold text-navy">Your answer</label>
                  <input
                    id={`spr-${q.id}`}
                    key={q.id}
                    type="text"
                    inputMode="text"
                    autoComplete="off"
                    spellCheck={false}
                    maxLength={6}
                    value={typeof answers[q.id] === "string" ? (answers[q.id] as string) : ""}
                    onChange={(e) => typeAnswer(e.target.value.replace(/[^0-9./\-−]/g, ""))}
                    aria-describedby={`spr-help-${q.id}`}
                    className="h-12 w-40 rounded-[10px] border border-navy px-3 font-display text-lg tabular-nums text-navy focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-deep"
                  />
                  <p id={`spr-help-${q.id}`} className="text-[13px] text-slate-600">
                    Type a number. Use a slash for fractions (7/3) and a period for decimals. No mixed numbers or units.
                  </p>
                </div>
              )}
              {!q.spr && mod && (
                <ChoiceList qid={q.id} letters={["A", "B", "C", "D"]} choices={q.choices} render={(t) => t}
                  choice={typeof answers[q.id] === "number" ? (answers[q.id] as number) : null}
                  eliminated={eliminated}
                  onChoose={(k) => setAnswers((a) => {
                    const next = { ...a };
                    if (k === null) delete next[q.id];
                    else next[q.id] = k;
                    return next;
                  })}
                  onEliminate={(choices) => updateTool({ tool: "eliminated", question: q.id, choices })} />
              )}
              {!q.spr && !mod && <div role="radiogroup" aria-labelledby={`prompt-${q.id}`} onKeyDown={onChoiceKey} className="flex flex-col gap-2.5">
                {q.choices.map((t, k) => {
                  const on = answers[q.id] === k;
                  return (
                    <button
                      key={`${q.id}-${k}`}
                      ref={(el) => { choiceRefs.current[k] = el; }}
                      type="button"
                      role="radio"
                      aria-checked={on}
                      // Roving tab stop: Tab lands on the selected choice (or the first), arrows move within.
                      tabIndex={answers[q.id] === undefined ? (k === 0 ? 0 : -1) : on ? 0 : -1}
                      onClick={() => pick(k)}
                      // Selected = solid blue border + tinted fill. Keyboard focus = dashed navy ring set apart from the card.
                      className={`flex cursor-pointer items-center gap-3.5 rounded-[10px] text-left text-base text-navy focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-dashed focus-visible:outline-navy ${on ? "border-2 border-blue-deep bg-sky px-[15px] py-3" : "border border-navy bg-white px-4 py-[13px] hover:bg-slate-50"}`}
                    >
                      <span className={`grid size-7 shrink-0 place-items-center rounded-full border-[1.5px] border-navy text-[13px] font-bold ${on ? "border-blue-deep bg-blue-deep text-white" : ""}`}>{"ABCD"[k]}</span>
                      {t}
                    </button>
                  );
                })}
              </div>}
            </div>
          </section>
        </main>
      )}

      {view === "intro" && mod && (
        <main id="main" className="flex flex-1 items-center justify-center px-5 py-10">
          <div className="flex max-w-[560px] flex-col items-center gap-4 text-center" data-testid="module-intro">
            <span className="text-xs font-bold tracking-[0.06em] text-slate">MODULE {mod.index} OF {mod.of}</span>
            <h2 className="text-[30px] font-extrabold">{mod.title}</h2>
            <p className="font-semibold text-navy" data-testid="module-time">{n} questions · {duration(mod.time_seconds ?? mod.time_minutes * 60)}</p>
            {mod.extended_time && <p className="text-sm text-slate-600">Includes your extended time setting (time and a half).</p>}
            {mod.directions && <p className="leading-relaxed text-slate-600">{mod.directions}</p>}
            {mod.index > 1 && (
              <p className="text-sm leading-relaxed text-slate-600">Your earlier modules are locked in. The clock for this module starts when you press Start.</p>
            )}
            <button type="button" onClick={start} className="btn btn-primary min-h-[50px] px-6">Start module {mod.index}</button>
          </div>
        </main>
      )}

      {view === "review" && (
        <main id="main" className="flex flex-1 justify-center px-5 pb-32 pt-10">
          <div className="flex w-full max-w-[720px] flex-col items-center gap-5 text-center">
            <h2 className="text-[32px] font-extrabold">Check your work</h2>
            <p className="text-slate-600">
              {moreModules
                ? "You can still go back to any question in this module. Once you move on, you can't return to it."
                : "You can still go back to any question before you submit. After submitting, you can't change your answers."}
            </p>
            <div className="flex w-full flex-col gap-4 rounded-2xl border border-line p-5">
              <div className="flex flex-wrap justify-center gap-[18px] text-[13px] text-slate-600">
                <span className="flex items-center gap-1.5"><span className="size-3.5 rounded-[3px] bg-navy" />Answered {answered}</span>
                <span className="flex items-center gap-1.5"><span className="size-3.5 rounded-[3px] border-[1.5px] border-dashed border-slate-400" />Unanswered {n - answered}</span>
                <span className="flex items-center gap-1.5"><Bookmark className="size-3.5 fill-red-600 text-red-600" aria-hidden="true" />For review {marked.length}</span>
              </div>
              {grid("lg")}
            </div>
          </div>
        </main>
      )}

      {view === "break" && (
        <main id="main" className="flex flex-1 items-center justify-center px-5 pb-32 pt-10">
          <div className="flex max-w-[520px] flex-col items-center gap-4 text-center" data-testid="section-break">
            <span className="grid size-14 place-items-center rounded-full bg-sky text-blue-deep"><Check className="size-7" strokeWidth={3} aria-hidden="true" /></span>
            <h2 className="text-[28px] font-extrabold">{q.section} done</h2>
            <p className="leading-relaxed text-slate-600">
              Next up: {qs[i + 1]?.section}, {qs.filter((x) => x.section === qs[i + 1]?.section).length} questions. The clock keeps running, and you can still go back to {q.section} from the question menu.
            </p>
            <button type="button" onClick={goNext} className="btn btn-primary min-h-[50px] px-6">Start {qs[i + 1]?.section}</button>
          </div>
        </main>
      )}

      {view === "done" && (
        <main id="main" className="flex flex-1 items-center justify-center px-5 py-10">
          <div className="flex max-w-[520px] flex-col items-center gap-4 text-center">
            <span className="pop grid size-16 place-items-center rounded-full bg-green-600 text-white"><Check className="size-8" strokeWidth={3} aria-hidden="true" /></span>
            <h2 className="text-[32px] font-extrabold">{timeUp ? "Time's up. Diagnostic submitted" : "Diagnostic submitted"}</h2>
            <p className="leading-relaxed text-slate-600">
              {mod
                ? `All ${mod.of} modules done.`
                : `${answered} of ${n} answered in ${Math.max(1, Math.round((runner.time_limit - timeLeft) / 60))} min.`}{" "}
              Your results include a domain breakdown and where to start.
            </p>
            <Link to={`/app/results/${runner.id}`} className="btn btn-primary min-h-[50px] px-6">See results</Link>
          </div>
        </main>
      )}

      {view !== "done" && view !== "intro" && (
        <footer className="sticky bottom-0 flex items-center justify-between gap-3 border-t-2 border-navy bg-white px-5 py-2.5">
          <span className="hidden text-sm font-semibold sm:block">{user.first_name}</span>
          <div className="relative" ref={navRef}>
            <button
              ref={navToggleRef}
              type="button"
              aria-expanded={navOpen}
              aria-controls="question-menu"
              onClick={() => setNavOpen(!navOpen)}
              className="flex cursor-pointer items-center gap-1.5 rounded-lg bg-navy px-3.5 py-[9px] text-sm font-semibold text-white"
            >
              {view === "review" ? "Review page" : view === "break" ? "Section break" : `Question ${i + 1} of ${n}`}
              {navOpen ? <ChevronDown className="size-[15px]" aria-hidden="true" /> : <ChevronUp className="size-[15px]" aria-hidden="true" />}
            </button>
            {navOpen && (
              // Fixed to the viewport and centred, so it never runs off the edge on a phone
              // (the toggle sits at the left edge there).
              <div id="question-menu" className="fixed bottom-[76px] left-1/2 z-30 flex w-[min(300px,calc(100vw-32px))] -translate-x-1/2 flex-col gap-3 rounded-[14px] border border-line bg-white p-4 shadow-[0_20px_40px_-16px_rgba(16,28,56,0.35)]">
                <span className="text-center font-display font-bold">{mod ? mod.title : "Diagnostic questions"}</span>
                {legend}
                {grid("sm")}
                <button type="button" onClick={() => { setView("review"); setNavOpen(false); }} className="cursor-pointer rounded-[9px] border border-blue-deep bg-white p-2 font-semibold text-blue-deep">
                  Go to review page
                </button>
              </div>
            )}
          </div>
          <div className="flex gap-2">
            <button type="button" onClick={goBack} disabled={view === "q" && i === 0} className="min-h-[42px] cursor-pointer rounded-full bg-blue-deep px-[18px] font-semibold text-white disabled:cursor-default disabled:opacity-40">
              Back
            </button>
            <button type="button" onClick={goNext} className="min-h-[42px] cursor-pointer rounded-full bg-blue-deep px-[22px] font-semibold text-white">
              {view === "review" ? (moreModules ? "Next module" : "Submit") : view === "break" ? "Continue" : i === n - 1 ? "Review" : "Next"}
            </button>
          </div>
        </footer>
      )}

      <Dialog
        open={confirm !== null}
        onClose={() => !busy && setConfirm(null)}
        title={confirm === "exit" ? "Save and exit?" : moreModules ? "Finish this module?" : "Submit the diagnostic?"}
        actions={
          <>
            <button type="button" className="btn btn-secondary btn-sm" disabled={busy} onClick={() => setConfirm(null)}>{confirm === "exit" ? "Stay" : "Keep working"}</button>
            <button
              type="button"
              className="btn btn-primary btn-sm"
              disabled={busy}
              aria-busy={busy}
              onClick={async () => {
                if (confirm === "exit") {
                  setBusy(true);
                  await save();
                  await loadSummary(true);
                  nav(paths.dashboard);
                } else void submit();
              }}
            >
              {busy ? "Saving…" : confirm === "exit" ? "Save and exit" : moreModules ? "Next module" : "Submit"}
            </button>
          </>
        }
      >
        {confirm === "exit"
          ? mod
            ? view === "intro"
              ? "Your answers are saved. This module's clock starts when you press Start."
              : "Your answers are saved. This module's clock keeps running while you're away. If time runs out, the module is submitted with your saved answers."
            : "Your answers and remaining time are saved. The timer pauses until you come back."
          : (
            <>
              <p>
                You've answered {answered} of {n} questions.{" "}
                {moreModules ? "You can't come back to this module after you move on." : "You can't change answers after submitting."}
              </p>
              {blank.length > 0 && <p className="mt-2"><strong>Blank:</strong> {list(blank)}</p>}
              {markedNums.length > 0 && <p className="mt-1"><strong>Marked for review:</strong> {list(markedNums)}</p>}
            </>
          )}
      </Dialog>
    </div>
  );
}
