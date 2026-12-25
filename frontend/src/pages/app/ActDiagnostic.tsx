import { BookOpen, Bookmark, Flag } from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useNavigate } from "react-router";
import { Guard } from "../../components/app/AppShell";
import { Dialog, ErrorState } from "../../components/ds/feedback";
import { ChoiceList, HighlightablePassage, QuestionNavigator, ReviewList, TestTimer, useTestTools, type Range3 } from "../../components/learn/testTools";
import { DataTable } from "../../components/ds/table";
import { withRadicals } from "../../components/ds/prose";
import { ApiError } from "../../lib/api";
import { learning, type ActDxPassage, type ActDxQuestion, type ActDxState } from "../../lib/learning";
import { DesmosCalculator } from "../../components/learn/DesmosCalculator";
import { excerptFor, hasMarker } from "./actDxExcerpt.ts";

export default function ActDiagnostic() {
  return <Guard role="student" allowUnboarded>{() => <ActDxLoader />}</Guard>;
}

const finished = (s: { status?: string; phase?: string; review?: unknown }) =>
  s.status === "submitted" || s.phase === "done" || Boolean(s.review);

function ActDxLoader() {
  const nav = useNavigate();
  const [state, setState] = useState<ActDxState | null>(null);
  const [error, setError] = useState("");
  const [note, setNote] = useState("");
  const [transition, setTransition] = useState("");

  const toResults = useCallback((id: number) => {
    nav(`/app/results/${id}`, { replace: true });
  }, [nav]);

  const apply = useCallback((s: ActDxState, extra?: { note?: string; transition?: string }) => {
    if (finished(s)) {
      toResults(s.id);
      return;
    }
    setNote(extra?.note ?? "");
    setTransition(extra?.transition ?? "");
    setState(s);
  }, [toResults]);

  const load = useCallback(async (id: number) => {
    try {
      const s = await learning.actDxState(id);
      apply(s);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "We couldn't load this diagnostic.");
    }
  }, [apply]);

  useEffect(() => {
    learning.startActDiagnostic().then((r) => {
      if (finished(r)) {
        toResults(r.id);
        return;
      }
      return load(r.id);
    }, (e) => setError(e instanceof ApiError ? e.message : "We couldn't start the ACT diagnostic."));
  }, [load, toResults]);

  if (error) return <div className="mx-auto max-w-md p-8"><ErrorState title={error} onRetry={() => location.reload()} /></div>;
  if (!state) return <div className="grid min-h-svh place-items-center text-slate" role="status">Loading test…</div>;
  if (finished(state)) {
    return (
      <div className="mx-auto max-w-md p-8">
        <ErrorState title="Your results are ready." onRetry={() => toResults(state.id)} />
      </div>
    );
  }
  if (state.phase === "science_optional") {
    return <ScienceOptIn id={state.id} onDone={apply} />;
  }
  if (state.phase !== "module" || !state.module || !state.questions) {
    return (
      <div className="mx-auto max-w-md p-8">
        <ErrorState title="We couldn't load this section." onRetry={() => void load(state.id)} />
      </div>
    );
  }
  return (
    <ActDxRunner
      key={state.module.code}
      state={state}
      note={note}
      transition={transition}
      onState={apply}
    />
  );
}

function ScienceOptIn({ id, onDone }: { id: number; onDone: (s: ActDxState, extra?: { note?: string }) => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const choose = async (include: boolean) => {
    setBusy(true);
    setError("");
    try {
      const s = await learning.actDxSubmitModule(id, { include_science: include });
      onDone(s, { note: include ? "Science is optional and is not part of your composite." : "" });
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "We couldn't save that choice.");
      setBusy(false);
    }
  };
  return (
    <div className="mx-auto flex min-h-svh max-w-lg flex-col justify-center gap-5 px-5">
      <h1 className="text-[clamp(28px,4vw,36px)] font-extrabold">Add Science?</h1>
      <p className="leading-relaxed text-slate">Science is optional on this diagnostic. It is <strong>not</strong> part of the ACT composite. It takes about 6 more minutes and reports a band (strong / on track / developing), not a scale score.</p>
      {error && <ErrorState title={error} onRetry={() => { setError(""); setBusy(false); }} />}
      <div className="flex flex-wrap gap-3">
        <button type="button" disabled={busy} onClick={() => choose(true)} className="btn btn-primary min-h-12" data-testid="include-science">Include Science</button>
        <button type="button" disabled={busy} onClick={() => choose(false)} className="btn btn-secondary min-h-12" data-testid="skip-science">Skip Science</button>
      </div>
    </div>
  );
}

/** Passage text with {{n}} / {{n|text}} question markers. The marker for `current` is highlighted. */
export function markedText(text: string, current?: number) {
  const parts = text.split(/(\{\{\d+(?:\|[^}]*)?\}\})/g);
  return parts.map((part, i) => {
    const m = part.match(/^\{\{(\d+)(?:\|([^}]*))?\}\}$/);
    if (!m) return <span key={i}>{withRadicals(part)}</span>;
    const n = m[1];
    const on = current !== undefined && Number(n) === current;
    if (m[2] !== undefined) {
      return (
        <span key={i} data-q={n} className={`underline decoration-2 underline-offset-2 ${on ? "rounded bg-yellow-100 outline-2 outline-offset-1 outline-yellow-300" : ""}`}>
          {m[2]}
          <sup className="ml-0.5 font-sans text-[10px] font-bold no-underline">{n}</sup>
        </span>
      );
    }
    return (
      <span key={i} data-q={n} className={`mx-0.5 inline-flex size-5 items-center justify-center rounded border align-text-bottom text-[11px] font-bold ${on ? "border-blue-deep bg-blue-deep text-white" : "border-navy"}`}>{n}</span>
    );
  });
}

const parasOf = (passage: ActDxPassage) =>
  passage.paragraphs?.length ? passage.paragraphs : (passage.parts || []).flatMap((p) => p.paragraphs || []);

export function PassageView({ passage, questions, current }: { passage: ActDxPassage; questions: ActDxQuestion[]; current: number }) {
  const paras = parasOf(passage);
  const numbered = questions.some((q) => q.passage_ref === passage.ref) && paras.length > 1;
  const tables = passage.tables || (passage.table ? [passage.table] : []);
  // Label tables when there is more than one, or when the text or questions refer to "Table n".
  const mentionsTable = [...paras, ...questions.map((q) => q.stem || "")].some((t) => /\bTable \d/.test(t));
  const caption = (i: number) => (tables.length > 1 || mentionsTable ? `Table ${i + 1}` : undefined);
  return (
    <article className="flex flex-col gap-3 text-[15px] leading-[1.8]">
      {passage.title && <h2 className="font-display text-lg font-extrabold">{passage.title}</h2>}
      {passage.label && <p className="text-xs font-semibold uppercase tracking-wide text-slate">{passage.label}</p>}
      {paras.map((p, i) => (
        <p key={i} className="font-passage">
          {numbered && <span className="mr-2 inline-block w-5 text-right text-xs font-semibold text-slate-400">{i + 1}</span>}
          {/* data-para: the highlighter counts offsets within this element */}
          <span data-para={i}>{markedText(p, current)}</span>
        </p>
      ))}
      {tables.map((t, i) => (
        <div key={i} className="max-w-full overflow-x-auto">
          <DataTable table={t} caption={caption(i)} />
        </div>
      ))}
    </article>
  );
}

const STAGES = ["E", "M1", "M2", "R"];

function sectionStep(module: NonNullable<ActDxState["module"]>) {
  if (module.optional) return "Optional section · not part of your composite";
  const i = STAGES.indexOf(module.stage);
  const part = module.stage === "M1" ? " · part 1 of 2" : module.stage === "M2" ? " · part 2 of 2" : "";
  return i >= 0 ? `Section ${i + 1} of ${STAGES.length}${part}` : "";
}

function SectionIntro({ state, message, busy, error, onStart }: { state: ActDxState; message: string; busy: boolean; error: string; onStart: () => void }) {
  const module = state.module!;
  const count = state.questions?.length ?? 0;
  return (
    <main id="main" className="mx-auto flex min-h-svh max-w-lg flex-col justify-center gap-5 px-5 py-10">
      {message && <p className="text-sm font-semibold text-blue-deep" role="status" data-testid="module-transition">{message}</p>}
      <div className="flex flex-col gap-1">
        <p className="text-xs font-semibold uppercase tracking-wide text-slate">{sectionStep(module)}</p>
        <h1 className="text-[clamp(28px,4vw,36px)] font-extrabold">{module.section}</h1>
        <p className="font-semibold text-navy">{count} questions · {module.time_minutes} minutes</p>
        {state.extended_time && <p className="text-sm text-slate" data-testid="extended-time">Time and a half, from your extended-time setting.</p>}
      </div>
      {module.directions && <p className="leading-relaxed text-slate-600">{module.directions}</p>}
      <p className="text-sm text-slate">The timer starts when you press Start. You can't come back to this section after you submit it.</p>
      {error && <p className="text-sm font-semibold text-red-600" role="alert">{error}</p>}
      <button type="button" disabled={busy} aria-busy={busy} onClick={onStart} className="btn btn-primary min-h-12 self-start" data-testid="start-section">
        {busy ? "Starting…" : "Start section"}
      </button>
    </main>
  );
}

function ActDxRunner({
  state, note, transition, onState,
}: {
  state: ActDxState;
  note: string;
  transition: string;
  onState: (s: ActDxState, extra?: { note?: string; transition?: string }) => void;
}) {
  const qs = state.questions!;
  // Remember the open question per section, so a reload comes back to it.
  const spot = `aptora:actdx:${state.id}:${state.module!.code}`;
  const [i, setIState] = useState(() => Math.min(Number(sessionStorage.getItem(spot)) || 0, qs.length - 1));
  const setI = (next: number | ((n: number) => number)) =>
    setIState((n) => {
      const v = typeof next === "function" ? next(n) : next;
      sessionStorage.setItem(spot, String(v));
      return v;
    });
  const [answers, setAnswers] = useState<Record<number, { choice: number | null; guessed: boolean; flagged: boolean; started: number }>>(() => {
    const o: Record<number, { choice: number | null; guessed: boolean; flagged: boolean; started: number }> = {};
    for (const q of qs) o[q.id] = { choice: q.choice, guessed: q.guessed, flagged: q.flagged, started: Date.now() };
    return o;
  });
  // Phones only (the passage sits beside the question from 800px up): is the full passage open? Kept per section.
  // A section whose questions point at underlined parts shows that sentence with the choices, so it starts closed.
  const [passageOpen, setPassageOpenState] = useState(() => {
    const saved = sessionStorage.getItem(`${spot}:passage`);
    if (saved) return saved === "1";
    return !(state.passages || []).some((p) => qs.some((item) => item.passage_ref === p.ref && hasMarker(parasOf(p), item.num)));
  });
  const toggled = useRef(false);
  const togglePassage = () => {
    toggled.current = true;
    sessionStorage.setItem(`${spot}:passage`, passageOpen ? "0" : "1");
    setPassageOpenState(!passageOpen);
  };
  const [timeLeft, setTimeLeft] = useState(state.remaining_seconds ?? 0);
  const [busy, setBusy] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [startError, setStartError] = useState("");
  const [toolError, setToolError] = useState("");
  const moduleCode = state.module!.code;
  const send = useCallback((u: Parameters<typeof learning.actDxTools>[1], signal: AbortSignal) => learning.actDxTools(state.id, u, signal), [state.id]);
  const reload = useCallback(() => learning.actDxState(state.id).then((s) => s.tools), [state.id]);
  const { tools, update } = useTestTools(state.tools, send, setToolError, reload);
  const started = Boolean(state.started);
  const questionRef = useRef<HTMLElement>(null);
  const passageRef = useRef<HTMLDivElement>(null);
  const excerptRef = useRef<HTMLDivElement>(null);
  const deadline = useRef(Date.now() + (state.remaining_seconds ?? 0) * 1000);

  useEffect(() => {
    const o: Record<number, { choice: number | null; guessed: boolean; flagged: boolean; started: number }> = {};
    for (const q of qs) o[q.id] = { choice: q.choice, guessed: q.guessed, flagged: q.flagged, started: Date.now() };
    setAnswers(o);
  }, [moduleCode]); // eslint-disable-line react-hooks/exhaustive-deps

  const q = qs[Math.min(i, qs.length - 1)];
  const live = answers[q.id] || { choice: q.choice, guessed: q.guessed, flagged: q.flagged, started: Date.now() };

  const save = useCallback(async (qid: number, patch: Partial<{ choice: number | null; guessed: boolean; flagged: boolean }>) => {
    const cur = answers[qid];
    const next = { ...cur, ...patch };
    setAnswers((a) => ({ ...a, [qid]: next }));
    const time_ms = Date.now() - (cur?.started ?? Date.now());
    await learning.actDxAnswer(state.id, { question: qid, choice: next.choice, guessed: next.guessed, flagged: next.flagged, time_ms });
  }, [answers, state.id]);

  // The server owns the clock. Count down to its deadline instead of subtracting a second per tick,
  // so a throttled background tab can't drift and then jump when it resyncs.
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
  }, [moduleCode, started]);

  const submit = useCallback(async (timedOut = false) => {
    if (busy) return;
    setBusy(true);
    setConfirming(false);
    try {
      const next = await learning.actDxSubmitModule(state.id, { module: state.module?.code });
      const stage = state.module?.stage;
      const part = stage === "M1" ? " part 1" : stage === "M2" ? " part 2" : "";
      const label = `${state.module?.section || "Section"}${part}`;
      onState(next, {
        transition: timedOut ? `Time was up on ${label}, so it was submitted.` : `${label} submitted.`,
        note: timedOut ? "Time ran out on that section." : "",
      });
    } catch (e) {
      onState(state, { note: e instanceof ApiError ? e.message : "We couldn't submit that section." });
    }
    setBusy(false);
  }, [busy, onState, state]);

  const armed = useRef(false);
  useEffect(() => {
    armed.current = started && (state.remaining_seconds ?? 0) > 5;
  }, [moduleCode, started, state.remaining_seconds]);
  useEffect(() => {
    if (timeLeft === 0 && armed.current) {
      armed.current = false;
      void submit(true);
    }
  }, [timeLeft]); // eslint-disable-line react-hooks/exhaustive-deps

  // On a new question, bring the question into view: reset its own scroll on wide screens,
  // and on phones (passage stacked above) scroll down to it if it is off screen.
  const first = useRef(true);
  useEffect(() => {
    if (first.current) {
      first.current = false;
      return;
    }
    const el = questionRef.current;
    if (!el) return;
    el.scrollTop = 0;
    // With the passage closed, start at the excerpt so it and the choices fit on one screen.
    if (!window.matchMedia("(min-width: 800px)").matches) (excerptRef.current || el).scrollIntoView({ block: "start" });
  }, [i]);

  // Side by side, keep the passage scrolled to the current question's marker.
  useEffect(() => {
    const box = passageRef.current;
    if (!box || !window.matchMedia("(min-width: 800px)").matches) return;
    const mark = box.querySelector<HTMLElement>(`[data-q="${q.num}"]`);
    if (!mark) return;
    const top = mark.getBoundingClientRect().top - box.getBoundingClientRect().top + box.scrollTop;
    if (top < box.scrollTop + 40 || top > box.scrollTop + box.clientHeight - 80) box.scrollTo({ top: Math.max(0, top - box.clientHeight / 3) });
  }, [q.num, started]);

  const passage = useMemo(
    () => (state.passages || []).find((p) => p.ref === q.passage_ref) || state.passages?.[0],
    [state.passages, q],
  );
  const excerpt = useMemo(() => (passage ? excerptFor(parasOf(passage), q.num) : null), [passage, q.num]);

  // Phones: opening the passage lands on this question's part of it; closing it comes back to the question.
  useEffect(() => {
    if (!toggled.current) return;
    toggled.current = false;
    const box = passageRef.current;
    const mark = box?.querySelector<HTMLElement>(`[data-q="${q.num}"]`);
    if (passageOpen) (mark || box)?.scrollIntoView({ block: mark ? "center" : "start" });
    else questionRef.current?.scrollIntoView({ block: "start" });
  }, [passageOpen]); // eslint-disable-line react-hooks/exhaustive-deps

  const begin = async () => {
    setBusy(true);
    setStartError("");
    try {
      onState(await learning.actDxBegin(state.id), { note });
    } catch (e) {
      setStartError(e instanceof ApiError ? e.message : "We couldn't start this section. Try again.");
    }
    setBusy(false);
  };

  if (!started) return <SectionIntro state={state} message={transition} busy={busy} error={startError} onStart={() => void begin()} />;

  const blank = qs.filter((item) => answers[item.id]?.choice == null).length;
  const flagged = qs.filter((item) => answers[item.id]?.flagged).length;
  const last = i >= qs.length - 1;
  // Where this question sits in the whole diagnostic (the server counts the sections this student will take).
  const { before, total } = state.progress || {};
  const overall = typeof before === "number" && typeof total === "number" && total >= before + qs.length ? { before, total } : null;

  return (
    <div className="flex min-h-svh flex-col bg-canvas min-[800px]:h-svh">
      <header className="sticky top-0 z-20 flex flex-wrap items-center justify-between gap-2 border-b border-line bg-white px-4 py-3">
        <h1 className="font-display text-lg font-bold">ACT<span className="hidden sm:inline"> diagnostic</span> · {state.module!.section}</h1>
        {/* Its own row on phones (with the passage button); beside the title from 800px up. */}
        <div className="order-last flex w-full items-center justify-between gap-2 min-[800px]:order-none min-[800px]:mr-auto min-[800px]:ml-3 min-[800px]:w-auto">
          <p className="min-w-0 text-sm font-semibold text-navy" data-testid="dx-progress">
            {overall ? (
              <>Question {overall.before + i + 1} of {overall.total}<span className="font-normal text-slate"> · {i + 1} of {qs.length} in this section</span></>
            ) : (
              <>Question {i + 1} of {qs.length}</>
            )}
          </p>
          {passage && (
            <button type="button" aria-expanded={passageOpen} aria-controls="dx-passage" onClick={togglePassage}
              className="btn btn-secondary btn-sm min-h-11 shrink-0 min-[800px]:hidden" data-testid="passage-toggle">
              <BookOpen className="size-4" aria-hidden="true" /> {passageOpen ? "Hide passage" : excerpt ? "Show full passage" : "Show passage"}
            </button>
          )}
        </div>
        {/* The ACT allows a calculator on Math only. Graphs are kept per question for this tab's session. */}
        {state.module!.key === "math" && <DesmosCalculator storageKey={`aptora:desmos:act-dx:${state.id}`} tag={String(q.id)} className="ml-auto" />}
        <TestTimer timeLeft={timeLeft} />
      </header>
      {(note || toolError) && <p className="bg-amber-50 px-4 py-2 text-sm text-amber-800" role="status">{toolError || note}</p>}
      <main
        id="main"
        className={`mx-auto grid w-full flex-1 gap-4 p-4 min-[800px]:min-h-0 min-[800px]:grid-rows-[minmax(0,1fr)] ${passage ? "max-w-[1100px] min-[800px]:grid-cols-2" : "max-w-[640px]"}`}
      >
        {passage && (
          <div ref={passageRef} id="dx-passage" className={`min-w-0 scroll-mt-32 rounded-2xl border border-line bg-white p-4 min-[800px]:overflow-y-auto ${passageOpen ? "" : "max-[799px]:hidden"}`}>
            <HighlightablePassage passageRef={passage.ref} current={q.num} ranges={tools.highlights[passage.ref] || []}
              onChange={(ranges: Range3[]) => update({ tool: "highlights", passage: passage.ref, ranges })}>
              <PassageView passage={passage} questions={qs} current={q.num} />
            </HighlightablePassage>
          </div>
        )}
        <section ref={questionRef} aria-label="Question" className="flex min-w-0 scroll-mt-32 flex-col gap-3 rounded-2xl border border-line bg-white p-4 min-[800px]:overflow-y-auto">
          <QuestionNavigator current={i} onGo={setI}
            items={qs.map((item, idx) => ({ key: item.id, label: idx + 1, answered: answers[item.id]?.choice != null, flagged: Boolean(answers[item.id]?.flagged) }))} />
          {/* Phones, passage closed: the sentence this question is about, right above the choices. */}
          {excerpt && !passageOpen && (
            <div ref={excerptRef} className="scroll-mt-32 rounded-xl border-l-4 border-blue-deep bg-canvas px-3 py-2 min-[800px]:hidden" data-testid="passage-excerpt">
              <p className="text-sm font-semibold text-slate">From the passage</p>
              <p className="font-passage text-[15px] leading-relaxed">{markedText(excerpt, q.num)}</p>
            </div>
          )}
          <div className="font-medium leading-relaxed">{markedText(q.stem || "")}</div>
          {q.table && <div className="overflow-x-auto"><DataTable table={q.table} /></div>}
          <ChoiceList qid={q.id} letters={q.letters} choices={q.choices} choice={live.choice} render={withRadicals}
            eliminated={tools.eliminated[String(q.id)] || []}
            onChoose={(k) => void save(q.id, { choice: k })}
            onEliminate={(choices) => update({ tool: "eliminated", question: q.id, choices })} />
          <div className="flex flex-wrap gap-2">
            {/* Labels stay the same either way; the pressed state shows as a filled icon and tinted button. */}
            <button type="button" aria-pressed={live.guessed} onClick={() => void save(q.id, { guessed: !live.guessed })} className={`btn btn-secondary min-h-11 text-sm ${live.guessed ? "border-blue-deep! bg-sky! text-blue-deep!" : ""}`} data-testid="guessed">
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
            <button type="button" disabled={busy} onClick={() => setConfirming(true)} className={`btn ${last ? "btn-primary" : "btn-secondary"}`} data-testid="submit-module">Submit section</button>
            {!last && (
              <button type="button" onClick={() => setI((n) => n + 1)} className="btn btn-primary" data-testid="next-q">Next</button>
            )}
          </div>
        </div>
      </footer>
      <Dialog
        open={confirming}
        onClose={() => !busy && setConfirming(false)}
        title={`Submit ${state.module!.section}?`}
        actions={
          <>
            <button type="button" className="btn btn-secondary btn-sm" disabled={busy} onClick={() => setConfirming(false)}>Keep working</button>
            <button type="button" className="btn btn-primary btn-sm" disabled={busy} aria-busy={busy} onClick={() => void submit(false)} data-testid="confirm-submit">
              {busy ? "Submitting…" : "Submit section"}
            </button>
          </>
        }
      >
        <p>
          You've answered {qs.length - blank} of {qs.length} questions{blank ? ` and left ${blank} blank` : ""}
          {flagged ? `, with ${flagged} flagged for review` : ""}. You can't come back to this section after you submit.
        </p>
        <ReviewList label="Blank" items={qs.map((_, idx) => ({ num: idx + 1, idx })).filter(({ idx }) => answers[qs[idx].id]?.choice == null)}
          onGo={(idx) => { setConfirming(false); setI(idx); }} />
        <ReviewList label="Flagged" items={qs.map((_, idx) => ({ num: idx + 1, idx })).filter(({ idx }) => answers[qs[idx].id]?.flagged)}
          onGo={(idx) => { setConfirming(false); setI(idx); }} />
      </Dialog>
    </div>
  );
}
