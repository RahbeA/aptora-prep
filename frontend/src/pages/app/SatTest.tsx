import { Bookmark, Flag } from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Navigate, useNavigate, useParams } from "react-router";
import { Guard } from "../../components/app/AppShell";
import { Dialog, ErrorState } from "../../components/ds/feedback";
import { withRadicals } from "../../components/ds/prose";
import { DataTable } from "../../components/ds/table";
import { DesmosCalculator } from "../../components/learn/DesmosCalculator";
import { ReferenceSheet } from "../../components/learn/ReferenceSheet";
import { useTitle } from "../../components/learn/bits";
import { ChoiceList, HighlightablePassage, QuestionNavigator, ReviewList, TestTimer, useTestTools, type Range3 } from "../../components/learn/testTools";
import { createTabOrder } from "../../components/learn/testTools.math.ts";
import { ApiError } from "../../lib/api";
import { learning, type SatPassage, type SatTestState } from "../../lib/learning";
import { paths } from "../../routes";
import { markedText } from "./ActDiagnostic";
import { PhoneTestBar, usePassageOpen, type NavItem } from "./testPhoneNav";

type Extra = { note?: string; transition?: string };

/** One SAT practice test sitting (full-length or a section), module by module. The server owns the clock,
 * the routing to module 2 and every answer. */
export default function SatTest() {
  return <Guard role="student">{() => <Loader />}</Guard>;
}

function Loader() {
  const { id = "" } = useParams();
  const navigate = useNavigate();
  const [state, setState] = useState<SatTestState | null>(null);
  const [error, setError] = useState(false);
  const [extra, setExtra] = useState<{ note: string; transition: string }>({ note: "", transition: "" });
  useTitle("SAT practice test");
  const load = useCallback(() => {
    setError(false);
    learning.satTestState(id).then(setState, () => setError(true));
  }, [id]);
  useEffect(load, [load]);
  const onState = useCallback((s: SatTestState, e: Extra = {}) => {
    setState(s);
    setExtra({ note: e.note || "", transition: e.transition || "" });
  }, []);
  useEffect(() => {
    if (state?.phase === "done") navigate(paths.satTestResults(state.id), { replace: true });
  }, [state, navigate]);
  if (error) return <main id="main" className="p-6"><ErrorState title="Couldn't load this test" onRetry={load} /></main>;
  if (!state) return <main id="main" className="p-6 text-slate" aria-busy="true">Loading…</main>;
  if (state.phase === "done") return <Navigate to={paths.satTestResults(state.id)} replace />;
  const key = `${state.id}:${state.module!.code}`;
  if (!state.started) return <Intro key={key} state={state} transition={extra.transition} note={extra.note} onState={onState} />;
  return <Runner key={key} state={state} note={extra.note} onState={onState} />;
}

function Intro({ state, transition, note, onState }: { state: SatTestState; transition: string; note: string; onState: (s: SatTestState, e?: Extra) => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const sec = state.section!;
  const mod = state.module!;
  const steps = state.steps || [];
  const step = steps.findIndex((s) => s.current);
  const begin = async () => {
    setBusy(true);
    setError("");
    try {
      onState(await learning.satTestBegin(state.id), { note });
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "We couldn't start this module. Try again.");
      setBusy(false);
    }
  };
  return (
    <main id="main" className="mx-auto flex min-h-svh max-w-lg flex-col justify-center gap-5 px-5 py-10">
      {transition && <p className="text-sm font-semibold text-blue-deep" role="status" data-testid="module-transition">{transition}</p>}
      <div className="flex flex-col gap-1">
        <p className="text-xs font-semibold uppercase tracking-wide text-slate">
          Practice test {state.form}{steps.length > 2 ? ` · Part ${step + 1} of ${steps.length}` : " · Section test"}
        </p>
        <h1 className="text-[clamp(28px,4vw,36px)] font-extrabold">{sec.name}, module {mod.stage}</h1>
        <p className="font-semibold text-navy">{state.question_count ?? 0} questions · {mod.minutes} minutes</p>
        {state.extended_time && <p className="text-sm text-slate" data-testid="extended-time">Time and a half, from your extended-time setting.</p>}
      </div>
      {state.after_break && (
        <p className="rounded-xl bg-sky p-3.5 text-sm text-navy" data-testid="break-note">
          Reading and Writing is done. On the SAT, a 10-minute break comes before Math. Take one now if you like: the Math timer starts only when you press Start.
        </p>
      )}
      {mod.directions && <p className="leading-relaxed text-slate-600">{mod.directions}</p>}
      {mod.stage === 2 && <p className="text-sm text-slate">Module 2 is picked from how you did on module 1.</p>}
      <p className="text-sm text-slate">
        The timer starts when you press Start and keeps running if you leave, so finish the module in one go. Your answers save as you go. You can't come back to a module after you submit it.
      </p>
      {error && <p className="text-sm font-semibold text-red-600" role="alert">{error}</p>}
      <button type="button" disabled={busy} aria-busy={busy} onClick={() => void begin()} className="btn btn-primary min-h-12 self-start" data-testid="start-module">
        {busy ? "Starting…" : "Start module"}
      </button>
    </main>
  );
}

/** A passage as the student reads it. Every block the highlighter can mark carries data-para, counted in order. */
function SatPassageView({ passage }: { passage: SatPassage }) {
  let n = 0;
  const para = (text: string) => <span data-para={n++}>{markedText(text)}</span>;
  return (
    <article className="flex flex-col gap-3 text-[15px] leading-[1.8]">
      {passage.paragraphs.map((p, i) => <p key={`p${i}`} className="font-passage">{para(p)}</p>)}
      {passage.parts.map((part, i) => (
        <div key={`t${i}`} className="flex flex-col gap-2">
          {part.label && <h2 className="text-sm font-bold text-navy">{part.label}</h2>}
          {part.paragraphs.map((p, j) => <p key={j} className="font-passage">{para(p)}</p>)}
        </div>
      ))}
      {passage.notes.length > 0 && (
        <>
          {passage.intro && <p className="font-passage">{passage.intro}</p>}
          <ul className="flex list-disc flex-col gap-1.5 pl-5">
            {passage.notes.map((note, i) => <li key={`n${i}`} className="font-passage">{para(note)}</li>)}
          </ul>
        </>
      )}
      {passage.table && <div className="max-w-full overflow-x-auto"><DataTable table={passage.table} /></div>}
    </article>
  );
}

type Live = { choice: number | null; text: string; guessed: boolean; flagged: boolean; started: number };
const answered = (a?: Live) => Boolean(a && (a.choice != null || a.text));
// Bluebook's answer box: 5 characters, or 6 when the answer starts with a minus sign.
const sprEntry = (raw: string) => {
  const v = raw.replace(/[^0-9./-]/g, "");
  return v.slice(0, v.startsWith("-") ? 6 : 5);
};

function Runner({ state, note, onState }: { state: SatTestState; note: string; onState: (s: SatTestState, e?: Extra) => void }) {
  const qs = state.questions!;
  const sec = state.section!;
  const mod = state.module!;
  const [i, setIState] = useState(() => Math.min(state.current ?? 0, qs.length - 1));
  const [answers, setAnswers] = useState<Record<number, Live>>(() =>
    Object.fromEntries(qs.map((q) => [q.id, { choice: q.choice, text: q.text, guessed: q.guessed, flagged: q.flagged, started: Date.now() }])));
  const [timeLeft, setTimeLeft] = useState(state.remaining_seconds ?? 0);
  const [busy, setBusy] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [saveError, setSaveError] = useState("");
  const send = useCallback((u: Parameters<typeof learning.satTestTools>[1], signal: AbortSignal) => learning.satTestTools(state.id, u, signal), [state.id]);
  const reload = useCallback(() => learning.satTestState(state.id).then((s) => s.tools), [state.id]);
  const { tools, update } = useTestTools(state.tools, send, setSaveError, reload);
  const questionRef = useRef<HTMLElement>(null);
  const passageRef = useRef<HTMLDivElement>(null);
  // Phones only (the passage sits beside the question from 800px up): is the passage open? Kept per module.
  const [passageOpen, togglePassage] = usePassageOpen(`aptora:sat-test:${state.id}:${mod.code}:passage`);
  const deadline = useRef(Date.now() + (state.remaining_seconds ?? 0) * 1000);
  const typing = useRef<Record<number, ReturnType<typeof setTimeout>>>({});

  // The open question is kept on the server, so reopening the test (any tab, any device) lands on it.
  const setI = (next: number | ((n: number) => number)) =>
    setIState((n) => {
      const v = typeof next === "function" ? next(n) : next;
      if (v !== n) void learning.satTestPosition(state.id, v).catch(() => undefined);
      return v;
    });
  const q = qs[Math.min(i, qs.length - 1)];
  const live = answers[q.id];
  const passage = useMemo(() => (state.passages || []).find((p) => p.ref === q.passage_ref), [state.passages, q]);

  // Each Math question keeps its own calculator graph, saved on the server (tab + counter order, as for the tools).
  const graphs = useRef<Record<number, unknown>>(Object.fromEntries(qs.map((x) => [x.id, x.graph ?? null])));
  const [graphOrder] = useState(createTabOrder);
  const onGraph = useCallback((tag: string, graph: unknown) => {
    const qid = Number(tag);
    if (!qid || !(qid in graphs.current)) return;
    graphs.current[qid] = graph;
    return learning.satTestGraph(state.id, qid, graph, { tab: graphOrder.tab, seq: graphOrder.next() });
  }, [state.id, graphOrder]);

  const latest = useRef(answers);
  latest.current = answers;
  const push = useCallback(async (qid: number, next: Live) => {
    try {
      await learning.satTestAnswer(state.id, { question: qid, choice: next.choice, text: next.text, guessed: next.guessed, flagged: next.flagged,
        time_ms: Date.now() - next.started, current: i });
      setSaveError("");
    } catch (e) {
      setSaveError(e instanceof ApiError ? e.message : "That answer didn't save. Check your connection and answer it again.");
    }
  }, [state.id, i]);
  const save = useCallback((qid: number, patch: Partial<Live>, delay = 0) => {
    const next = { ...latest.current[qid], ...patch };
    setAnswers((a) => ({ ...a, [qid]: next }));
    clearTimeout(typing.current[qid]);
    if (delay) typing.current[qid] = setTimeout(() => void push(qid, next), delay);
    else void push(qid, next);
  }, [push]);

  useEffect(() => {
    deadline.current = Date.now() + (state.remaining_seconds ?? 0) * 1000;
    setTimeLeft(state.remaining_seconds ?? 0);
  }, [state]);
  useEffect(() => {
    // Count down to the server's deadline rather than a second per tick, so a throttled tab can't drift.
    const tick = () => setTimeLeft(Math.max(0, Math.ceil((deadline.current - Date.now()) / 1000)));
    tick();
    const t = setInterval(tick, 250);
    document.addEventListener("visibilitychange", tick);
    return () => {
      clearInterval(t);
      document.removeEventListener("visibilitychange", tick);
    };
  }, []);

  const name = `${sec.name}, module ${mod.stage}`;
  const submit = useCallback(async (timedOut = false) => {
    if (busy) return;
    setBusy(true);
    setConfirming(false);
    // A typed answer still waiting on its save goes first.
    await Promise.all(Object.entries(typing.current).map(([qid, t]) => {
      clearTimeout(t);
      return push(Number(qid), latest.current[Number(qid)]);
    }));
    typing.current = {};
    try {
      const next = await learning.satTestSubmitModule(state.id, mod.code);
      onState(next, { transition: timedOut ? `Time was up on ${name}, so it was submitted.` : `${name} submitted.` });
    } catch (e) {
      onState(state, { note: e instanceof ApiError ? e.message : "We couldn't submit that module. Try again." });
      setBusy(false);
    }
  }, [busy, onState, state, mod.code, name, push]);

  // At zero, submit the module. The server also submits it on its own once the time (plus a short grace) is up.
  const armed = useRef((state.remaining_seconds ?? 0) > 0);
  useEffect(() => {
    if (timeLeft === 0 && armed.current) {
      armed.current = false;
      void submit(true);
    }
  }, [timeLeft]); // eslint-disable-line react-hooks/exhaustive-deps

  const first = useRef(true);
  useEffect(() => {
    if (first.current) {
      first.current = false;
      return;
    }
    const el = questionRef.current;
    if (!el) return;
    el.scrollTop = 0;
    if (window.matchMedia("(min-width: 800px)").matches) return;
    // Phones: an open passage sits on top with the question right under it, so start at the top of the page.
    if (passage && passageOpen) window.scrollTo({ top: 0 });
    else el.scrollIntoView({ block: "start" });
  }, [i]); // eslint-disable-line react-hooks/exhaustive-deps

  // Each question brings its own passage on phones (a scroll box there): start it at the top.
  useEffect(() => {
    if (passageRef.current && !window.matchMedia("(min-width: 800px)").matches) passageRef.current.scrollTop = 0;
  }, [passage?.ref]);

  // Phones: opening the passage brings it on screen.
  const toggled = useRef(false);
  useEffect(() => {
    if (!toggled.current) return;
    toggled.current = false;
    if (passageOpen) window.scrollTo({ top: 0 });
  }, [passageOpen]);

  const navItems: NavItem[] = qs.map((item) => ({ key: item.id, label: item.num, answered: answered(answers[item.id]), flagged: Boolean(answers[item.id]?.flagged) }));
  const blank = qs.filter((item) => !answered(answers[item.id])).length;
  const flagged = qs.filter((item) => answers[item.id]?.flagged).length;
  const last = i >= qs.length - 1;

  return (
    <div className="flex min-h-svh flex-col bg-canvas min-[800px]:h-svh">
      <header className="sticky top-0 z-20 flex flex-wrap items-center justify-between gap-2 border-b border-line bg-white px-4 py-3">
        <h1 className="font-display text-lg font-bold">SAT {state.form} · {name}</h1>
        {/* A calculator is allowed on the whole Math section and not on Reading and Writing (facts.md). */}
        {state.calculator && (
          <div className="ml-auto flex items-center gap-2">
            <ReferenceSheet />
            <DesmosCalculator storageKey={`aptora:desmos:sat-test:${state.id}`} tag={String(q.id)} graph={graphs.current[q.id]} onGraph={onGraph} />
          </div>
        )}
        <TestTimer timeLeft={timeLeft} />
        <PhoneTestBar items={navItems} current={i} onGo={setI}
          passage={passage ? { open: passageOpen, onToggle: () => { toggled.current = true; togglePassage(); }, controls: "test-passage" } : undefined} />
      </header>
      {(note || saveError) && <p className="bg-amber-50 px-4 py-2 text-sm text-amber-800" role="status">{saveError || note}</p>}
      <main id="main" className={`mx-auto grid w-full flex-1 gap-4 p-4 min-[800px]:min-h-0 min-[800px]:grid-rows-[minmax(0,1fr)] ${passage ? "max-w-[1100px] min-[800px]:grid-cols-2" : "max-w-[640px]"}`}>
        {passage && (
          <div ref={passageRef} id="test-passage" data-testid="test-passage"
            className={`min-w-0 overflow-y-auto rounded-2xl border border-line bg-white p-4 max-[799px]:max-h-[45svh] ${passageOpen ? "" : "max-[799px]:hidden"}`}>
            <HighlightablePassage passageRef={passage.ref} ranges={tools.highlights[passage.ref] || []}
              onChange={(ranges: Range3[]) => update({ tool: "highlights", passage: passage.ref, ranges })}>
              <SatPassageView passage={passage} />
            </HighlightablePassage>
          </div>
        )}
        <section ref={questionRef} aria-label="Question" className="flex min-w-0 scroll-mt-32 flex-col gap-3 rounded-2xl border border-line bg-white p-4 min-[800px]:overflow-y-auto">
          {/* From 800px up. On phones the header's "Question n of N" button opens the same list in a sheet. */}
          <div className="hidden min-[800px]:block">
            <QuestionNavigator current={i} onGo={setI} items={navItems} />
          </div>
          <p className="hidden text-xs font-semibold text-slate min-[800px]:block" data-testid="question-number">Question {q.num} of {qs.length}</p>
          <div className="font-medium leading-relaxed" id={`prompt-${q.id}`}>{withRadicals(q.stem || "")}</div>
          {q.table && <div className="overflow-x-auto"><DataTable table={q.table} /></div>}
          {q.spr ? (
            <div className="flex flex-col gap-2">
              <label htmlFor={`spr-${q.id}`} className="text-sm font-semibold text-navy">Your answer</label>
              <input id={`spr-${q.id}`} key={q.id} type="text" inputMode="text" autoComplete="off" spellCheck={false} maxLength={6}
                value={live.text} data-testid="spr-input"
                onChange={(e) => save(q.id, { text: sprEntry(e.target.value) }, 600)}
                onBlur={() => typing.current[q.id] && save(q.id, {})}
                aria-describedby={`spr-help-${q.id}`}
                className="h-12 w-40 rounded-[10px] border border-navy px-3 font-display text-lg tabular-nums text-navy focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-deep" />
              <p id={`spr-help-${q.id}`} className="text-[13px] text-slate-600">
                Type a number: up to 5 characters, or 6 with a minus sign. Use a slash for fractions (7/3) and a period for decimals. No mixed numbers or units.
              </p>
            </div>
          ) : (
            <ChoiceList qid={q.id} letters={q.letters} choices={q.choices} choice={live.choice} render={withRadicals}
              eliminated={tools.eliminated[String(q.id)] || []}
              onChoose={(k) => save(q.id, { choice: k })}
              onEliminate={(choices) => update({ tool: "eliminated", question: q.id, choices })} />
          )}
          <div className="flex flex-wrap gap-2">
            <button type="button" aria-pressed={live.guessed} onClick={() => save(q.id, { guessed: !live.guessed })} className={`btn btn-secondary min-h-11 text-sm ${live.guessed ? "border-blue-deep! bg-sky! text-blue-deep!" : ""}`}>
              <Flag className={`size-4 ${live.guessed ? "fill-current" : ""}`} aria-hidden="true" /> I guessed
            </button>
            <button type="button" aria-pressed={live.flagged} onClick={() => save(q.id, { flagged: !live.flagged })} className={`btn btn-secondary min-h-11 text-sm ${live.flagged ? "border-amber-500! bg-amber-50! text-amber-800!" : ""}`} data-testid="flag">
              <Bookmark className={`size-4 ${live.flagged ? "fill-current" : ""}`} aria-hidden="true" /> Mark for review
            </button>
          </div>
        </section>
      </main>
      <footer className="sticky bottom-0 z-20 border-t border-line bg-white px-4 py-3">
        <div className={`mx-auto flex w-full items-center justify-between gap-2 ${passage ? "max-w-[1100px]" : "max-w-[640px]"}`}>
          <button type="button" disabled={i === 0} onClick={() => setI((n) => n - 1)} className="btn btn-secondary">Back</button>
          <div className="flex gap-2">
            <button type="button" disabled={busy} onClick={() => setConfirming(true)} className={`btn ${last ? "btn-primary" : "btn-secondary"}`} data-testid="submit-module">Submit module</button>
            {!last && <button type="button" onClick={() => setI((n) => n + 1)} className="btn btn-primary" data-testid="next-q">Next</button>}
          </div>
        </div>
      </footer>
      <Dialog open={confirming} onClose={() => !busy && setConfirming(false)} title={`Submit ${name}?`}
        actions={
          <>
            <button type="button" className="btn btn-secondary btn-sm" disabled={busy} onClick={() => setConfirming(false)}>Keep working</button>
            <button type="button" className="btn btn-primary btn-sm" disabled={busy} aria-busy={busy} onClick={() => void submit(false)} data-testid="confirm-submit">
              {busy ? "Submitting…" : "Submit module"}
            </button>
          </>
        }>
        <p>
          You've answered {qs.length - blank} of {qs.length} questions{blank ? ` and left ${blank} blank` : ""}
          {flagged ? `, with ${flagged} marked for review` : ""}. You can't come back to this module after you submit.
        </p>
        <ReviewList label="Blank" items={qs.map((item, idx) => ({ num: item.num, idx })).filter(({ idx }) => !answered(answers[qs[idx].id]))}
          onGo={(idx) => { setConfirming(false); setI(idx); }} />
        <ReviewList label="Flagged" items={qs.map((item, idx) => ({ num: item.num, idx })).filter(({ idx }) => answers[qs[idx].id]?.flagged)}
          onGo={(idx) => { setConfirming(false); setI(idx); }} />
      </Dialog>
    </div>
  );
}
