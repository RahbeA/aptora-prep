import { ArrowLeft, ArrowRight, Bookmark, CircleCheck, CirclePlay, Circle, NotebookPen, RotateCcw, X } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router";
import { Ace } from "../../components/Ace";
import { Guard } from "../../components/app/AppShell";
import { PickLink } from "../../components/app/PickLink";
import { CardSkeleton, ErrorState, LockedCard } from "../../components/ds/feedback";
import { blockFor } from "../../components/learn/blocks/registry";
import { Segs, useMinWidth, useTitle } from "../../components/learn/bits";
import { DesmosCalculator } from "../../components/learn/DesmosCalculator";
import { completeLead, LEVEL_NOTE, startStep, stepLabel } from "../../components/learn/lessonEnd";
import { ApiError } from "../../lib/api";
import { courses, levelName, useLoad, type Completion, type Lesson, type MasteryStep } from "../../lib/courses";
import { knowledgeApi, PICK_CTA, pickHeading, type Pick } from "../../lib/knowledge";
import { loadSummary } from "../../lib/learning";
import { paths } from "../../routes";
import NotFound from "../NotFound";

export default function LessonPage() {
  return <Guard role="student">{() => <LessonLoader />}</Guard>;
}

function LessonLoader() {
  const { lesson: slug } = useParams();
  const { data, error, notFound, reload } = useLoad(slug ?? null, () => courses.lesson(slug!));
  useTitle(data?.title);
  if (notFound) return <NotFound />;
  if (error) return <div className="grid min-h-svh place-items-center p-6"><ErrorState title="Couldn't load this lesson" onRetry={reload} /></div>;
  if (!data) return <div className="mx-auto flex min-h-svh max-w-xl flex-col justify-center p-6"><CardSkeleton /></div>;
  if (data.locked) {
    return (
      <div className="mx-auto flex min-h-svh max-w-md flex-col justify-center gap-4 p-6">
        <LockedCard
          title={data.title}
          prereqs={data.blocking.map((b) => ({ name: b.name, status: levelName(b.level), done: b.level > 0 }))}
          action={data.blocking[0] ? { label: `Go to ${data.blocking[0].name}`, to: paths.skill(data.blocking[0].slug) } : undefined}
        />
        <Link to={paths.chapter(data.chapter.slug)} className="text-sm font-semibold">Back to chapter</Link>
      </div>
    );
  }
  return <Player key={data.slug} lesson={data} />;
}

const LEVELS = ["Not started", "Familiar", "Proficient", "Mastered"];

function Player({ lesson }: { lesson: Lesson }) {
  const N = lesson.steps.length;
  const p = lesson.progress;
  // Coming back from a finished mastery check (?after=check): carry on at the step after it.
  const [search, setSearch] = useSearchParams();
  const [start] = useState(() => startStep(lesson.steps, p.step, p.completed, search.get("after") === "check"));
  const [step, setStep] = useState(start);
  const [furthest, setFurthest] = useState(p.completed ? Math.max(start, N - 1) : Math.max(start, Math.min(p.step, N - 1)));
  // Gating steps passed so far, by index. Each check unlocks only itself.
  const [passed, setPassed] = useState<Set<number>>(() => new Set(p.passed));
  // Each step's own scratch state (revealed lines, picks, check results), kept while moving between steps.
  const [blockState, setBlockState] = useState<Record<number, unknown>>({});
  const [done, setDone] = useState<Completion | null>(null);
  const [finishing, setFinishing] = useState(false);
  const [finishError, setFinishError] = useState("");
  const [bookmarked, setBookmarked] = useState(p.bookmarked);
  const [notesOpen, setNotesOpen] = useState(false);
  const wide = useMinWidth(1000);
  const notesWide = useMinWidth(760);
  const main = useRef<HTMLElement>(null);

  // Study time: count seconds while the tab is visible, and send them with each save.
  const last = useRef(Date.now());
  const take = useCallback(() => {
    const now = Date.now();
    const s = document.visibilityState === "visible" ? Math.round((now - last.current) / 1000) : 0;
    last.current = now;
    return s;
  }, []);
  const save = useCallback((data: { step?: number; bookmarked?: boolean; notes?: string } = {}) => courses.progress(lesson.slug, { ...data, elapsed: take() }).catch(() => {}), [lesson.slug, take]);

  useEffect(() => {
    if (!search.has("after")) return;
    if (start < N && start !== Math.min(p.step, N - 1)) void save({ step: start });
    setSearch({}, { replace: true });
  }, []); // once, on arrival

  useEffect(() => {
    const beat = setInterval(() => save(), 60_000);
    const vis = () => (document.visibilityState === "hidden" ? save() : (last.current = Date.now()));
    document.addEventListener("visibilitychange", vis);
    return () => {
      clearInterval(beat);
      document.removeEventListener("visibilitychange", vis);
      save();
    };
  }, [save]);

  const showComplete = step === N;
  const go = (i: number) => {
    const next = Math.max(0, Math.min(i, done || p.completed ? N : N - 1));
    setStep(next);
    setFurthest((f) => Math.max(f, next));
    if (next < N) void save({ step: next });
    main.current?.scrollTo({ top: 0 });
    window.scrollTo({ top: 0 });
  };

  const cur = lesson.steps[step];
  const block = cur ? blockFor(cur.kind) : undefined;
  const stepPassed = passed.has(step);
  const gate = !!block?.gates && !stepPassed;
  const allPassed = lesson.steps.every((s, i) => !blockFor(s.kind)?.gates || passed.has(i));
  const playerProps = cur && block ? {
    step: cur, index: step, lesson, passed: stepPassed, onPassed: () => setPassed((ps) => new Set(ps).add(step)),
    state: blockState[step], setState: (v: unknown) => setBlockState((b) => ({ ...b, [step]: v })),
    next: step < N - 1 ? () => go(step + 1) : undefined,
  } : null;
  const footer = block?.footer && playerProps ? block.footer(playerProps) : null;
  const last_ = step === N - 1;

  const finish = async () => {
    setFinishing(true);
    setFinishError("");
    try {
      const c = await courses.complete(lesson.slug);
      setDone(c);
      void loadSummary(true);
      setFurthest(N);
      setStep(N);
      window.scrollTo({ top: 0 });
    } catch (e) {
      setFinishError(e instanceof ApiError ? e.message : "Couldn't save. Check your connection and try again.");
    } finally {
      setFinishing(false);
    }
  };

  const toggleBookmark = () => {
    const v = !bookmarked;
    setBookmarked(v);
    void save({ bookmarked: v });
  };

  const stepLabels = lesson.steps.map(stepLabel);
  const labels = [...stepLabels, "Complete"];
  const chapterLabel = `${lesson.unit.name} ${lesson.chapter.n}`;

  return (
    <div className="flex min-h-svh flex-col bg-white">
      <header className="sticky top-0 z-20 flex h-[60px] items-center gap-3.5 border-b border-line bg-white px-4">
        <Link to={paths.chapter(lesson.chapter.slug)} aria-label="Close lesson" className="grid size-[38px] shrink-0 place-items-center rounded-[10px] border border-line text-slate-600 hover:border-slate-300">
          <X className="size-[18px]" aria-hidden="true" />
        </Link>
        <div className="flex min-w-0 flex-1 flex-col gap-[5px]">
          <span className="truncate text-[13px] font-semibold">
            {lesson.title} <span className="font-medium text-slate">· {lesson.course.title} · {chapterLabel}</span>
          </span>
          <span className="grid max-w-[420px] gap-1" style={{ gridTemplateColumns: `repeat(${N + 1}, 1fr)` }} role="progressbar" aria-label="Lesson progress" aria-valuemin={1} aria-valuemax={N + 1} aria-valuenow={step + 1}>
            {labels.map((_, i) => <span key={i} className={`h-[5px] rounded ${i < step ? "bg-blue-deep" : i === step ? "bg-[#93c5fd]" : "bg-line"}`} />)}
          </span>
        </div>
        {lesson.math && <DesmosCalculator storageKey={`aptora:desmos:lesson:${lesson.slug}`} />}
        <button type="button" onClick={toggleBookmark} aria-label={bookmarked ? "Remove bookmark" : "Bookmark this lesson"} aria-pressed={bookmarked}
          className={`grid size-[38px] shrink-0 cursor-pointer place-items-center rounded-[10px] border border-line bg-white ${bookmarked ? "text-blue-deep" : "text-slate-600"}`}>
          <Bookmark className="size-[18px]" fill={bookmarked ? "currentColor" : "none"} aria-hidden="true" />
        </button>
        <button type="button" onClick={() => setNotesOpen((o) => !o)} aria-label="My notes" aria-expanded={notesOpen}
          className={`grid size-[38px] shrink-0 cursor-pointer place-items-center rounded-[10px] border border-line text-slate-600 ${notesOpen ? "bg-sky" : "bg-white"}`}>
          <NotebookPen className="size-[18px]" aria-hidden="true" />
        </button>
      </header>

      <div className="flex min-h-0 flex-1">
        {wide && (
          <nav aria-label="Lesson outline" className="flex w-[260px] shrink-0 flex-col gap-1 border-r border-line bg-canvas px-3.5 py-5">
            <p className="mx-2 mb-2 text-[11px] font-bold tracking-[0.07em] text-slate">CHAPTER {lesson.chapter.n}</p>
            {lesson.outline.map((o) =>
              o.slug === lesson.slug ? (
                <div key={o.slug} className="flex flex-col gap-0.5 rounded-xl border border-line bg-white p-2">
                  <span className="flex items-center gap-2.5 pb-1.5 text-[13px] font-bold"><CirclePlay className="size-4 text-blue-deep" aria-hidden="true" />{o.title}</span>
                  {labels.map((l, i) => {
                    const reachable = i <= furthest && (i < N || !!done || p.completed);
                    return (
                      <button key={i} type="button" disabled={!reachable} onClick={() => go(i)} aria-current={i === step ? "step" : undefined}
                        className={`rounded-[7px] py-1.5 pl-[26px] pr-2 text-left text-[13px] ${reachable ? "cursor-pointer" : "cursor-default"} ${i === step ? "bg-sky font-bold" : "font-medium"} ${i <= furthest ? "text-navy" : "text-slate-400"}`}>
                        {l}
                      </button>
                    );
                  })}
                </div>
              ) : (
                <Link key={o.slug} to={paths.lesson(o.slug)} className="flex items-center gap-2.5 rounded-[9px] p-2 text-[13px] text-slate hover:bg-white">
                  {o.status === "done" ? <CircleCheck className="size-4 text-green-600" aria-hidden="true" /> : <Circle className="size-4 text-slate-300" aria-hidden="true" />}
                  {o.title}
                </Link>
              ),
            )}
            <div className="mt-auto flex flex-col gap-2 rounded-xl border border-line bg-white p-3">
              <span className="text-[11px] font-bold tracking-[0.07em] text-slate">SKILLS IN THIS LESSON</span>
              {lesson.skills.map((s) => (
                <Link key={s.slug} to={paths.skill(s.slug)} className="flex items-center justify-between gap-2 text-xs font-semibold text-navy">
                  {s.name}<Segs level={Math.max(s.level, LEVELS.indexOf(done?.skills.find((x) => x.slug === s.slug)?.to ?? ""))} size="xs" />
                </Link>
              ))}
            </div>
          </nav>
        )}

        <main ref={main} id="main" className="flex min-w-0 flex-1 flex-col items-center px-5 pb-[120px] pt-9">
          {notesOpen && !notesWide && <Notes lesson={lesson} save={save} className="mb-6 w-full max-w-[720px] rounded-2xl border" />}
          <article className={`flex w-full flex-col gap-[22px] ${!showComplete && cur.kind === "sim" ? "max-w-[1080px]" : "max-w-[720px]"}`}>
            {showComplete ? (
              <Complete lesson={lesson} result={done} onStep={go} />
            ) : (
              <>
                <p className="text-xs font-bold tracking-[0.07em] text-blue-deep">{step + 1} · {labels[step].toUpperCase()}</p>
                {block && playerProps ? (
                  <block.Player {...playerProps} />
                ) : (
                  <p className="rounded-xl bg-canvas p-4 text-slate-600">This step can't be shown in this version of the app. Continue to the next one.</p>
                )}
              </>
            )}
          </article>
        </main>

        {notesOpen && notesWide && <Notes lesson={lesson} save={save} className="w-[300px] shrink-0 border-l" />}
      </div>

      {!showComplete && (
        <footer className="sticky bottom-0 z-20 flex items-center justify-between gap-3 border-t border-line bg-white px-5 py-3">
          <button type="button" onClick={() => go(step - 1)} disabled={step === 0}
            className="flex min-h-[46px] cursor-pointer items-center gap-1.5 rounded-xl border border-line bg-white px-[18px] font-semibold text-navy disabled:cursor-default disabled:opacity-40">
            <ArrowLeft className="size-4" aria-hidden="true" /><span className="max-sm:sr-only">Previous</span>
          </button>
          <span className={`text-center text-[13px] text-slate ${footer?.secondary ? "max-sm:hidden" : ""}`} aria-live="polite">
            {finishError ? <span className="text-red-600">{finishError}</span>
              : last_ && !gate && !allPassed ? "Pass every knowledge check to finish."
                : <span className="whitespace-nowrap"><span className="max-sm:sr-only">Step </span>{step + 1} of {N}<span className="max-sm:hidden"> · {labels[step]}</span></span>}
          </span>
          <div className="flex gap-2">
            {footer?.secondary && (
              <button type="button" onClick={footer.secondary.onClick} disabled={footer.secondary.disabled} className="btn btn-secondary min-h-[46px] px-4 text-[15px]">
                {footer.secondary.icon === "retry" && <RotateCcw className="size-[15px]" aria-hidden="true" />}{footer.secondary.label}
              </button>
            )}
            {footer?.primary ? (
              <button type="button" onClick={footer.primary.onClick} disabled={footer.primary.disabled || footer.primary.busy} aria-busy={footer.primary.busy}
                className="btn btn-primary min-h-[46px] whitespace-nowrap px-[22px] text-[15px] max-sm:px-3.5">
                {footer.primary.busy ? "Saving…" : footer.primary.label}
              </button>
            ) : (
              <button type="button" disabled={gate || finishing || (last_ && !allPassed)} aria-busy={finishing}
                onClick={() => (last_ ? finish() : go(step + 1))}
                className="btn btn-primary min-h-[46px] whitespace-nowrap px-[22px] text-[15px] max-sm:px-3.5">
                {gate ? "Answer to continue" : last_ ? (finishing ? "Saving…" : "Finish lesson") : "Continue"}
                <ArrowRight className="size-4" aria-hidden="true" />
              </button>
            )}
          </div>
        </footer>
      )}
    </div>
  );
}

/** What's next after a lesson: the recommender's pick from live knowledge (this lesson's checks included), unless
 *  it's this lesson again; null while loading or when next-up is unavailable (then the course order's next lesson). */
function useNextPick(lesson: Lesson) {
  const [pick, setPick] = useState<Pick | null>(null);
  useEffect(() => {
    let live = true;
    knowledgeApi.nextUp().then((r) => live && r.pick && r.pick.to !== paths.lesson(lesson.slug) && setPick(r.pick), () => {});
    return () => { live = false; };
  }, [lesson.slug]);
  return pick;
}

function Complete({ lesson, result, onStep }: { lesson: Lesson; result: Completion | null; onStep: (i: number) => void }) {
  const pick = useNextPick(lesson);
  const next = lesson.next;
  const checkAt = lesson.steps.findIndex((s) => s.kind === "mastery");
  const check = checkAt >= 0 ? (lesson.steps[checkAt] as MasteryStep) : null;
  const moved = result?.skills ?? [];
  const level = moved[0]?.to;
  const btn = "btn min-h-[50px]";
  const primary = `${btn} btn-primary px-[22px]`;
  const secondary = `${btn} btn-secondary px-5`;
  const lead = completeLead({ hasCheck: !!check, checkTaken: !!check?.last, pickKind: pick?.kind ?? null, hasNext: !!next });
  const pickIsNext = !!pick && !!next && pick.to === paths.lesson(next.slug);
  return (
    <div className="flex flex-col items-center gap-4 py-6 text-center">
      <Ace skin="student" mood="proud" intro="celebrate" className="size-[120px] shrink-0" />
      <h1 className="text-4xl font-extrabold tracking-[-0.02em]">Lesson complete</h1>
      <p className="max-w-[460px] text-[17px] text-slate">You finished {lesson.title}.</p>
      {result && (
        <div className="flex flex-wrap justify-center gap-2.5">
          {moved.map((s) => (
            <span key={s.slug} className="rounded-xl bg-sky px-3.5 py-2.5 text-sm font-semibold text-blue-deep">{s.name} is now {s.to}</span>
          ))}
          {result.minutes > 0 && <span className="rounded-xl bg-[#fffaf0] px-3.5 py-2.5 text-sm font-semibold text-amber-700">+{result.minutes} min toward today's goal</span>}
          {result.xp > 0 && <span className="rounded-xl bg-[#fffaf0] px-3.5 py-2.5 text-sm font-semibold text-amber-700">+{result.xp} XP</span>}
        </div>
      )}
      {level && LEVEL_NOTE[level] && <p className="max-w-[460px] text-sm text-slate-600" data-testid="level-note">{LEVEL_NOTE[level]}</p>}
      {check && (
        <div className="mt-2 flex w-full max-w-[520px] flex-col gap-1.5 rounded-2xl border border-line bg-white p-4 text-left" data-testid="lesson-check">
          <span className="text-xs font-bold tracking-[0.07em] text-blue-deep">MASTERY CHECK</span>
          {check.last ? (
            <>
              <span className="font-display text-lg font-bold leading-tight">
                {check.last.passed ? "Passed" : "Not there yet"}: {check.last.right} of {check.last.total} right
              </span>
              <span className="text-sm text-slate-600">
                {check.last.passed
                  ? "You showed you can do this without hints."
                  : `You need ${check.need} right to pass. Look back at the worked examples, then try it again. It costs nothing to retry.`}
              </span>
              {!check.last.passed && (
                <button type="button" onClick={() => onStep(checkAt)} className="min-h-11 cursor-pointer self-start text-sm font-semibold text-blue-deep underline underline-offset-2">Try the check again</button>
              )}
            </>
          ) : (
            <>
              <span className="font-display text-lg font-bold leading-tight">You haven't taken the check yet</span>
              <span className="text-sm text-slate-600">{check.count} questions with no hints. It shows whether this lesson stuck.</span>
            </>
          )}
        </div>
      )}
      {pick && lead !== "check" && (
        <div className="mt-2 flex w-full max-w-[520px] flex-col gap-1.5 rounded-2xl border border-line bg-[#f5f8ff] p-4 text-left" data-testid="lesson-next-up">
          <span className="text-xs font-bold tracking-[0.07em] text-blue-deep">{lead === "pick" ? "UP NEXT" : "ALSO WORTH DOING"}{pick.minutes ? ` · ${pick.minutes} MIN` : ""}</span>
          <span className="font-display text-lg font-bold leading-tight">{pickHeading(pick)}</span>
          <span className="text-sm text-slate-600">{pick.reason}</span>
        </div>
      )}
      <div className="mt-2 flex flex-wrap justify-center gap-2.5">
        {lead === "check" && <button type="button" onClick={() => onStep(checkAt)} className={primary} data-testid="lesson-take-check">Take the mastery check</button>}
        {lead === "next" && next && <Link to={paths.lesson(next.slug)} className={primary}>Next lesson: {next.title}</Link>}
        {lead === "path" && <Link to={paths.forCourse(paths.courses, lesson.course.slug)} className={primary}>Back to your path</Link>}
        {pick && lead !== "check" && (
          <PickLink pick={pick} testId="lesson-next-up-cta" className={lead === "pick" ? primary : secondary}>{PICK_CTA[pick.kind]}</PickLink>
        )}
        {next && lead !== "next" && !(pickIsNext && lead === "pick") && <Link to={paths.lesson(next.slug)} className={secondary}>Next lesson: {next.title}</Link>}
        <Link to={paths.chapter(lesson.chapter.slug)} className={secondary}>Back to chapter</Link>
      </div>
    </div>
  );
}

function Notes({ lesson, save, className }: { lesson: Lesson; save: (d: { notes: string }) => Promise<unknown>; className: string }) {
  const [text, setText] = useState(lesson.progress.notes);
  const [status, setStatus] = useState<"saved" | "saving" | "unsaved">("saved");
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);
  const latest = useRef(text);
  const dirty = useRef(false);
  useEffect(() => () => {
    clearTimeout(timer.current);
    if (dirty.current) void save({ notes: latest.current });
  }, [save]);
  const change = (v: string) => {
    setText(v);
    latest.current = v;
    dirty.current = true;
    setStatus("unsaved");
    clearTimeout(timer.current);
    timer.current = setTimeout(async () => {
      setStatus("saving");
      await save({ notes: v });
      dirty.current = false;
      setStatus("saved");
    }, 800);
  };
  return (
    <aside className={`flex flex-col gap-3 border-line bg-[#fffdf7] p-5 ${className}`} aria-label="My notes">
      <div className="flex items-center justify-between">
        <h2 className="text-[17px] font-bold">My notes</h2>
        <span className="text-xs text-slate-400" aria-live="polite">Private · {status === "saved" ? "saved" : status === "saving" ? "saving…" : "editing"}</span>
      </div>
      <textarea value={text} onChange={(e) => change(e.target.value)} rows={10} maxLength={5000} aria-label="Notes for this lesson"
        placeholder="Jot down a rule or a trap to remember."
        className="resize-y rounded-xl border border-line bg-white p-3 text-sm leading-relaxed outline-none focus:border-blue focus:ring-4 focus:ring-blue/20" />
      <p className="text-xs text-slate-400">Notes are never shared with connected parents.</p>
    </aside>
  );
}
