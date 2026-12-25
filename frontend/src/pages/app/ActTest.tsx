import { Bookmark, Flag } from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Navigate, useNavigate, useParams } from "react-router";
import { Guard } from "../../components/app/AppShell";
import { Dialog, ErrorState } from "../../components/ds/feedback";
import { withRadicals } from "../../components/ds/prose";
import { DataTable } from "../../components/ds/table";
import { DesmosCalculator } from "../../components/learn/DesmosCalculator";
import { useTitle } from "../../components/learn/bits";
import { ChoiceList, HighlightablePassage, QuestionNavigator, ReviewList, TestTimer, useTestTools, type Range3 } from "../../components/learn/testTools";
import { createTabOrder } from "../../components/learn/testTools.math.ts";
import { ApiError } from "../../lib/api";
import { learning, type ActTestState } from "../../lib/learning";
import { paths } from "../../routes";
import { PassageView, markedText } from "./ActDiagnostic";
import { PhoneTestBar, usePassageOpen, type NavItem } from "./testPhoneNav";

const SECTION_NAME: Record<string, string> = { english: "English", math: "Math", reading: "Reading", science: "Science" };

/** One ACT practice test sitting (full-length or a section). The server owns the clock and every answer. */
export default function ActTest() {
  return <Guard role="student">{() => <Loader />}</Guard>;
}

function Loader() {
  const { id = "" } = useParams();
  const navigate = useNavigate();
  const [state, setState] = useState<ActTestState | null>(null);
  const [error, setError] = useState(false);
  const [extra, setExtra] = useState<{ note: string; transition: string }>({ note: "", transition: "" });
  useTitle("ACT practice test");
  const load = useCallback(() => {
    setError(false);
    learning.actTestState(id).then(setState, () => setError(true));
  }, [id]);
  useEffect(load, [load]);
  const onState = useCallback((s: ActTestState, e: { note?: string; transition?: string } = {}) => {
    setState(s);
    setExtra({ note: e.note || "", transition: e.transition || "" });
  }, []);
  useEffect(() => {
    if (state?.phase === "done") navigate(paths.actTestResults(state.id), { replace: true });
  }, [state, navigate]);
  if (error) return <main id="main" className="p-6"><ErrorState title="Couldn't load this test" onRetry={load} /></main>;
  if (!state) return <main id="main" className="p-6 text-slate" aria-busy="true">Loading…</main>;
  if (state.phase === "done") return <Navigate to={paths.actTestResults(state.id)} replace />;
  if (!state.started) return <IntroLoader key={`${state.id}:${state.section!.key}`} state={state} transition={extra.transition} note={extra.note} onState={onState} />;
  return <Runner key={`${state.id}:${state.section!.key}`} state={state} note={extra.note} onState={onState} />;
}

function IntroLoader({ state, transition, note, onState }: {
  state: ActTestState;
  transition: string;
  note: string;
  onState: (s: ActTestState, extra?: { note?: string; transition?: string }) => void;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const begin = async () => {
    setBusy(true);
    setError("");
    try {
      onState(await learning.actTestBegin(state.id), { note });
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "We couldn't start this section. Try again.");
      setBusy(false);
    }
  };
  return <Intro state={state} message={transition} busy={busy} error={error} onStart={() => void begin()} />;
}

function Intro({ state, message, busy, error, onStart }: { state: ActTestState; message: string; busy: boolean; error: string; onStart: () => void }) {
  const sec = state.section!;
  const full = state.kind === "full_length";
  return (
    <main id="main" className="mx-auto flex min-h-svh max-w-lg flex-col justify-center gap-5 px-5 py-10">
      {message && <p className="text-sm font-semibold text-blue-deep" role="status" data-testid="section-transition">{message}</p>}
      <div className="flex flex-col gap-1">
        <p className="text-xs font-semibold uppercase tracking-wide text-slate">
          Practice test {state.form}{full ? ` · Section ${sec.index + 1} of ${sec.count}` : " · Section test"}
        </p>
        <h1 className="text-[clamp(28px,4vw,36px)] font-extrabold">{SECTION_NAME[sec.key] || sec.name}</h1>
        <p className="font-semibold text-navy">{state.question_count ?? 0} questions · {sec.minutes} minutes</p>
        {state.extended_time && <p className="text-sm text-slate" data-testid="extended-time">Time and a half, from your extended-time setting.</p>}
      </div>
      {sec.directions && <p className="leading-relaxed text-slate-600">{sec.directions}</p>}
      <p className="text-sm text-slate">
        The timer starts when you press Start and keeps running if you leave, so finish in one sitting. Your answers save as you go. You can't come back to this section after you submit it.
      </p>
      {error && <p className="text-sm font-semibold text-red-600" role="alert">{error}</p>}
      <button type="button" disabled={busy} aria-busy={busy} onClick={onStart} className="btn btn-primary min-h-12 self-start" data-testid="start-section">
        {busy ? "Starting…" : "Start section"}
      </button>
    </main>
  );
}

type Live = { choice: number | null; guessed: boolean; flagged: boolean; started: number };

function Runner({ state, note, onState }: {
  state: ActTestState;
  note: string;
  onState: (s: ActTestState, extra?: { note?: string; transition?: string }) => void;
}) {
  const qs = state.questions!;
  const sec = state.section!;
  const started = Boolean(state.started);
  const [i, setIState] = useState(() => Math.min(state.current ?? 0, qs.length - 1));
  const [answers, setAnswers] = useState<Record<number, Live>>(() => {
    const o: Record<number, Live> = {};
    for (const q of qs) o[q.id] = { choice: q.choice, guessed: q.guessed, flagged: q.flagged, started: Date.now() };
    return o;
  });
  const [timeLeft, setTimeLeft] = useState(state.remaining_seconds ?? 0);
  const [busy, setBusy] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [saveError, setSaveError] = useState("");
  const send = useCallback((u: Parameters<typeof learning.actTestTools>[1], signal: AbortSignal) => learning.actTestTools(state.id, u, signal), [state.id]);
  const reload = useCallback(() => learning.actTestState(state.id).then((s) => s.tools), [state.id]);
  const { tools, update } = useTestTools(state.tools, send, setSaveError, reload);
  const questionRef = useRef<HTMLElement>(null);
  const passageRef = useRef<HTMLDivElement>(null);
  // Phones only (the passage sits beside the question from 800px up): is the passage open? Kept per section.
  const [passageOpen, togglePassage] = usePassageOpen(`aptora:act-test:${state.id}:${sec.key}:passage`);
  const deadline = useRef(Date.now() + (state.remaining_seconds ?? 0) * 1000);

  // The open question is kept on the server, so reopening the test (any tab, any device) lands on it.
  const setI = (next: number | ((n: number) => number)) =>
    setIState((n) => {
      const v = typeof next === "function" ? next(n) : next;
      if (v !== n) void learning.actTestPosition(state.id, v).catch(() => undefined);
      return v;
    });

  const q = qs[Math.min(i, qs.length - 1)];
  // Each Math question keeps its own calculator graph, saved on the server.
  const graphs = useRef<Record<number, unknown>>(Object.fromEntries(qs.map((x) => [x.id, x.graph ?? null])));
  // Tab + counter, as for the tools: an older graph save that lands late is ignored by the server.
  const [graphOrder] = useState(createTabOrder);
  const onGraph = useCallback((tag: string, graph: unknown) => {
    const qid = Number(tag);
    if (!qid || !(qid in graphs.current)) return;
    graphs.current[qid] = graph;
    // A refused graph (too big) rejects back to the calculator, which shows its "too large" bar.
    return learning.actTestGraph(state.id, qid, graph, { tab: graphOrder.tab, seq: graphOrder.next() });
  }, [state.id, graphOrder]);
  const live = answers[q.id] || { choice: q.choice, guessed: q.guessed, flagged: q.flagged, started: Date.now() };
  const passage = useMemo(() => (state.passages || []).find((p) => p.ref === q.passage_ref), [state.passages, q]);

  const save = useCallback(async (qid: number, patch: Partial<Live>) => {
    const cur = answers[qid];
    const next = { ...cur, ...patch };
    setAnswers((a) => ({ ...a, [qid]: next }));
    const time_ms = Date.now() - (cur?.started ?? Date.now());
    try {
      await learning.actTestAnswer(state.id, { question: qid, choice: next.choice, guessed: next.guessed, flagged: next.flagged, time_ms, current: i });
      setSaveError("");
    } catch (e) {
      setSaveError(e instanceof ApiError ? e.message : "That answer didn't save. Check your connection and choose it again.");
    }
  }, [answers, state.id, i]);

  // Count down to the server's deadline rather than a second per tick, so a throttled tab can't drift.
  useEffect(() => {
    deadline.current = Date.now() + (state.remaining_seconds ?? 0) * 1000;
    setTimeLeft(state.remaining_seconds ?? 0);
  }, [state]);
  useEffect(() => {
    if (!started) return;
    const tick = () => setTimeLeft(Math.max(0, Math.ceil((deadline.current - Date.now()) / 1000)));
    tick();
    const t = setInterval(tick, 250);
    document.addEventListener("visibilitychange", tick);
    return () => {
      clearInterval(t);
      document.removeEventListener("visibilitychange", tick);
    };
  }, [started]);

  const submit = useCallback(async (timedOut = false) => {
    if (busy) return;
    setBusy(true);
    setConfirming(false);
    const name = SECTION_NAME[sec.key] || sec.name;
    try {
      const next = await learning.actTestSubmitSection(state.id, sec.slug);
      onState(next, { transition: timedOut ? `Time was up on ${name}, so it was submitted.` : `${name} submitted.` });
    } catch (e) {
      onState(state, { note: e instanceof ApiError ? e.message : "We couldn't submit that section. Try again." });
      setBusy(false);
    }
  }, [busy, onState, state, sec]);

  // At zero, submit the section. The server also submits it on its own once the time (plus a short grace) is up.
  const armed = useRef(false);
  useEffect(() => {
    armed.current = started && (state.remaining_seconds ?? 0) > 0;
  }, [started, state.remaining_seconds]);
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

  // Keep the passage scrolled to the current question's marker (its own scroll box at every width).
  useEffect(() => {
    const box = passageRef.current;
    if (!box || !box.clientHeight) return;
    const mark = box.querySelector<HTMLElement>(`[data-q="${q.num}"]`);
    if (!mark) return;
    const top = mark.getBoundingClientRect().top - box.getBoundingClientRect().top + box.scrollTop;
    if (top < box.scrollTop + 40 || top > box.scrollTop + box.clientHeight - 80) box.scrollTo({ top: Math.max(0, top - box.clientHeight / 3) });
  }, [q.num, started, passageOpen]);

  // Phones: opening the passage brings it on screen.
  const toggled = useRef(false);
  useEffect(() => {
    if (!toggled.current) return;
    toggled.current = false;
    if (passageOpen) window.scrollTo({ top: 0 });
  }, [passageOpen]);

  const navItems: NavItem[] = qs.map((item) => ({ key: item.id, label: item.num, answered: answers[item.id]?.choice != null, flagged: Boolean(answers[item.id]?.flagged) }));

  const blank = qs.filter((item) => answers[item.id]?.choice == null).length;
  const flagged = qs.filter((item) => answers[item.id]?.flagged).length;
  const last = i >= qs.length - 1;
  const name = SECTION_NAME[sec.key] || sec.name;

  return (
    <div className="flex min-h-svh flex-col bg-canvas min-[800px]:h-svh">
      <header className="sticky top-0 z-20 flex flex-wrap items-center justify-between gap-2 border-b border-line bg-white px-4 py-3">
        <h1 className="font-display text-lg font-bold">ACT {state.form} · {name}</h1>
        {/* The ACT allows a calculator on Math only. */}
        {sec.key === "math" && <DesmosCalculator storageKey={`aptora:desmos:act-test:${state.id}`} tag={String(q.id)} graph={graphs.current[q.id]} onGraph={onGraph} className="ml-auto" />}
        <TestTimer timeLeft={timeLeft} />
        <PhoneTestBar items={navItems} current={i} onGo={setI}
          passage={passage ? { open: passageOpen, onToggle: () => { toggled.current = true; togglePassage(); }, controls: "test-passage" } : undefined} />
      </header>
      {(note || saveError) && <p className="bg-amber-50 px-4 py-2 text-sm text-amber-800" role="status">{saveError || note}</p>}
      <main id="main" className={`mx-auto grid w-full flex-1 gap-4 p-4 min-[800px]:min-h-0 min-[800px]:grid-rows-[minmax(0,1fr)] ${passage ? "max-w-[1100px] min-[800px]:grid-cols-2" : "max-w-[640px]"}`}>
        {passage && (
          <div ref={passageRef} id="test-passage" data-testid="test-passage"
            className={`min-w-0 overflow-y-auto rounded-2xl border border-line bg-white p-4 max-[799px]:max-h-[45svh] ${passageOpen ? "" : "max-[799px]:hidden"}`}>
            <HighlightablePassage passageRef={passage.ref} current={q.num} ranges={tools.highlights[passage.ref] || []}
              onChange={(ranges: Range3[]) => update({ tool: "highlights", passage: passage.ref, ranges })}>
              <PassageView passage={passage} questions={qs} current={q.num} />
            </HighlightablePassage>
          </div>
        )}
        <section ref={questionRef} aria-label="Question" className="flex min-w-0 scroll-mt-32 flex-col gap-3 rounded-2xl border border-line bg-white p-4 min-[800px]:overflow-y-auto">
          {/* From 800px up. On phones the header's "Question n of N" button opens the same list in a sheet. */}
          <div className="hidden min-[800px]:block">
            <QuestionNavigator current={i} onGo={setI} items={navItems} />
          </div>
          <p className="hidden text-xs font-semibold text-slate min-[800px]:block" data-testid="question-number">Question {q.num} of {qs.length}</p>
          <div className="font-medium leading-relaxed">{markedText(q.stem || "")}</div>
          {q.table && <div className="overflow-x-auto"><DataTable table={q.table} /></div>}
          <ChoiceList qid={q.id} letters={q.letters} choices={q.choices} choice={live.choice} render={withRadicals}
            eliminated={tools.eliminated[String(q.id)] || []}
            onChoose={(k) => void save(q.id, { choice: k })}
            onEliminate={(choices) => update({ tool: "eliminated", question: q.id, choices })} />
          <div className="flex flex-wrap gap-2">
            <button type="button" aria-pressed={live.guessed} onClick={() => void save(q.id, { guessed: !live.guessed })} className={`btn btn-secondary min-h-11 text-sm ${live.guessed ? "border-blue-deep! bg-sky! text-blue-deep!" : ""}`}>
              <Flag className={`size-4 ${live.guessed ? "fill-current" : ""}`} aria-hidden="true" /> I guessed
            </button>
            <button type="button" aria-pressed={live.flagged} onClick={() => void save(q.id, { flagged: !live.flagged })} className={`btn btn-secondary min-h-11 text-sm ${live.flagged ? "border-amber-500! bg-amber-50! text-amber-800!" : ""}`} data-testid="flag">
              <Bookmark className={`size-4 ${live.flagged ? "fill-current" : ""}`} aria-hidden="true" /> Flag for review
            </button>
          </div>
        </section>
      </main>
      <footer className="sticky bottom-0 z-20 border-t border-line bg-white px-4 py-3">
        <div className={`mx-auto flex w-full items-center justify-between gap-2 ${passage ? "max-w-[1100px]" : "max-w-[640px]"}`}>
          <button type="button" disabled={i === 0} onClick={() => setI((n) => n - 1)} className="btn btn-secondary">Back</button>
          <div className="flex gap-2">
            <button type="button" disabled={busy} onClick={() => setConfirming(true)} className={`btn ${last ? "btn-primary" : "btn-secondary"}`} data-testid="submit-section">Submit section</button>
            {!last && <button type="button" onClick={() => setI((n) => n + 1)} className="btn btn-primary" data-testid="next-q">Next</button>}
          </div>
        </div>
      </footer>
      <Dialog open={confirming} onClose={() => !busy && setConfirming(false)} title={`Submit ${name}?`}
        actions={
          <>
            <button type="button" className="btn btn-secondary btn-sm" disabled={busy} onClick={() => setConfirming(false)}>Keep working</button>
            <button type="button" className="btn btn-primary btn-sm" disabled={busy} aria-busy={busy} onClick={() => void submit(false)} data-testid="confirm-submit">
              {busy ? "Submitting…" : "Submit section"}
            </button>
          </>
        }>
        <p>
          You've answered {qs.length - blank} of {qs.length} questions{blank ? ` and left ${blank} blank` : ""}
          {flagged ? `, with ${flagged} flagged for review` : ""}. You can't come back to this section after you submit.
        </p>
        <ReviewList label="Blank" items={qs.map((item, idx) => ({ num: item.num, idx })).filter(({ idx }) => answers[qs[idx].id]?.choice == null)}
          onGo={(idx) => { setConfirming(false); setI(idx); }} />
        <ReviewList label="Flagged" items={qs.map((item, idx) => ({ num: item.num, idx })).filter(({ idx }) => answers[qs[idx].id]?.flagged)}
          onGo={(idx) => { setConfirming(false); setI(idx); }} />
      </Dialog>
    </div>
  );
}

