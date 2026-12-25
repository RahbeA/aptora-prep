import { ArrowRight, BookOpen, Check, ChevronDown, CircleCheck, CircleDot, Circle, ClipboardCheck, Lock, NotebookText, Play, Star } from "lucide-react";
import { useEffect, useState, type CSSProperties } from "react";
import { Link, useParams, useSearchParams } from "react-router";
import { Ace, AceEngine } from "../../components/Ace";
import { AppShell } from "../../components/app/AppShell";
import { CardSkeleton, EmptyState, ErrorState, LockedCard } from "../../components/ds/feedback";
import { ProgressBar } from "../../components/ds/meters";
import { courseIcon, Crumbs, Segs, statusSub, useMinWidth, useTitle } from "../../components/learn/bits";
import { courses, levelName, useLoad, type ChapterRow, type Course, type CourseIndex, type NextUp } from "../../lib/courses";
import { fmtDate } from "../../lib/learning";
import { bossUnits } from "../../games/bossUnits";
import { paths } from "../../routes";
import NotFound from "../NotFound";

const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? "" : "s"}`;

function Loading() {
  return <div className="mx-auto flex w-full max-w-[600px] flex-col gap-4"><CardSkeleton /><CardSkeleton /></div>;
}

// ============================================================================================
// Courses: the zig-zag path
// ============================================================================================

export function CoursesPage() {
  return (
    <AppShell role="student">
      <CoursesPath />
    </AppShell>
  );
}

function CoursesPath() {
  const index = useLoad("index", courses.index);
  const [params, setParams] = useSearchParams();
  const slug = params.get("course") ?? index.data?.default ?? null;
  const course = useLoad(slug, () => courses.course(slug!));
  useTitle(course.data ? `${course.data.title} path` : undefined);

  if (index.error || course.error) return <ErrorState title="Couldn't load your course" onRetry={() => (index.reload(), course.reload())} />;
  if (!index.data || !course.data) return <Loading />;
  const pick = (s: string) => {
    setParams({ course: s });
    window.scrollTo({ top: 0 });
    setTimeout(() => AceEngine.emit("hop", { target: "path" }), 400);
  };
  return <PathView index={index.data} course={course.data} onPick={pick} />;
}

const XS = [0, 58, 88, 58, 0, -58, -88, -58];
const FOLD_OVER = 6; // courses with more units than this fold all but the current one
type NodeKind = "d" | "s" | "c" | "o" | "l";
const KIND: Record<ChapterRow["status"], NodeKind> = { mastered: "d", in_progress: "s", current: "c", not_started: "o", locked: "l" };
const NODE: Record<NodeKind, { bg: string; ink: string; border: string; shadow: string; Icon: typeof Check }> = {
  d: { bg: "#101c38", ink: "#fff", border: "0", shadow: "#050b1a", Icon: Check },
  s: { bg: "#fff", ink: "#2563eb", border: "4px solid #3478f6", shadow: "#bcd3fb", Icon: BookOpen },
  c: { bg: "#2563eb", ink: "#fff", border: "0", shadow: "#1b46a8", Icon: Star },
  o: { bg: "#fff", ink: "#94a3b8", border: "3px solid #e2e8f0", shadow: "#e2e8f0", Icon: BookOpen },
  l: { bg: "#eef1f5", ink: "#a3adbb", border: "0", shadow: "#dde3ea", Icon: Lock },
};

/** A chapter page opened from inside a course: it keeps that course in its breadcrumb and back links. */
const chapterIn = (course: string, slug: string) => paths.forCourse(paths.chapter(slug), course);

function nodeCopy(c: ChapterRow, next: NextUp | null, course: string) {
  const chapter = chapterIn(course, c.slug);
  const k = KIND[c.status];
  const lessons = plural(c.lessons, "lesson");
  const none = c.lessons === 0;
  const meta =
    k === "d" ? `Mastered · ${lessons}`
    : k === "c" ? (next ? `Lesson ${c.lesson_index} of ${c.lessons} · ${next.resume ? `${next.minutes_left} min left` : `about ${next.minutes} min`}` : lessons)
    : k === "s" ? (none ? `${levelName(c.level)} · lessons coming soon` : c.target_started ? `In progress · lesson ${c.lesson_index} of ${c.lessons}` : `${levelName(c.level)} · ${c.lessons_done} of ${lessons} done`)
    : k === "o" ? (none ? "Lessons coming soon" : `Not started · ${lessons}`)
    : "Unlocks when its prerequisites reach Familiar";
  const lessonTo = c.target ? paths.lesson(c.target) : chapter;
  const cta =
    k === "d" ? { label: "Review", to: chapter }
    : k === "c" ? { label: next?.resume ? "Continue lesson" : "Start lesson", to: lessonTo }
    : k === "s" ? { label: none ? "View chapter" : "Continue", to: lessonTo }
    : k === "o" ? { label: none ? "View chapter" : "Start chapter", to: chapter }
    : { label: "See what unlocks it", to: chapter };
  return { meta, cta };
}

function PathView({ index, course, onPick }: { index: CourseIndex; course: Course; onPick: (slug: string) => void }) {
  const wide = useMinWidth(1200);
  const narrow = !useMinWidth(560);
  const [open, setOpen] = useState<string | null>(null);
  const [menu, setMenu] = useState(false);
  // A long course (the course map runs past 15 units) shows the unit holding the next lesson and folds the rest.
  const folds = course.units.length > FOLD_OVER;
  const home = (course.units.find((u) => u.current) ?? course.units[0])?.slug;
  const [unfolded, setUnfolded] = useState<Set<string>>(new Set());
  const isShown = (slug: string) => !folds || slug === home || unfolded.has(slug);
  const toggle = (slug: string) => setUnfolded((s) => {
    const next = new Set(s);
    if (!next.delete(slug)) next.add(slug);
    return next;
  });
  const Icon = courseIcon(course.icon);
  const k = narrow ? 0.6 : 1;
  let gi = 0;

  useEffect(() => (setOpen(null), setUnfolded(new Set())), [course.slug]);
  useEffect(() => {
    if (!open) return;
    const away = (e: PointerEvent) => !(e.target as Element).closest?.("[data-node]") && setOpen(null);
    document.addEventListener("pointerdown", away);
    return () => document.removeEventListener("pointerdown", away);
  }, [open]);
  useEffect(() => {
    const esc = (e: KeyboardEvent) => e.key === "Escape" && (setOpen(null), setMenu(false));
    window.addEventListener("keydown", esc);
    return () => window.removeEventListener("keydown", esc);
  }, []);

  return (
    <div className="flex items-start justify-center gap-10">
      <div className="flex min-w-0 max-w-[600px] flex-1 flex-col gap-2">
        <div className="sticky top-0 z-20 flex items-center justify-between gap-3 bg-canvas pb-3.5 pt-1 max-[899px]:top-14">
          <div className="relative">
            <button type="button" onClick={() => setMenu((m) => !m)} aria-haspopup="listbox" aria-expanded={menu}
              className="flex cursor-pointer items-center gap-3 rounded-2xl border border-line bg-white py-2 pl-2 pr-3.5 text-left text-navy hover:border-slate-300">
              <span className="grid size-10 shrink-0 place-items-center rounded-xl bg-[#eef4ff] text-blue-deep"><Icon className="size-5" aria-hidden="true" /></span>
              <span className="flex flex-col">
                <span className="text-xs font-medium text-slate">{course.exam_label} course</span>
                <span className="font-display text-xl font-extrabold tracking-[-0.01em]">{course.title}</span>
              </span>
              <ChevronDown className="ml-1 size-[18px] text-slate" aria-hidden="true" />
            </button>
            {menu && (
              <>
                <div className="fixed inset-0 z-40" onClick={() => setMenu(false)} />
                <div role="listbox" aria-label="Courses" className="absolute left-0 top-[calc(100%+8px)] z-41 flex w-[300px] flex-col gap-0.5 rounded-2xl border border-line bg-white p-2 shadow-[0_24px_48px_-20px_rgba(16,28,56,0.35)]">
                  {index.courses.map((c, i) => (
                    <div key={c.slug}>
                      {(i === 0 || c.exam !== index.courses[i - 1].exam) && (
                        <p className="mx-2.5 mb-1 mt-2 text-[11px] font-bold uppercase tracking-[0.07em] text-slate-400">{index.groups[c.exam]}</p>
                      )}
                      <button type="button" role="option" aria-selected={c.slug === course.slug} onClick={() => (setMenu(false), onPick(c.slug))}
                        className={`flex w-full cursor-pointer items-center gap-2.5 rounded-[10px] p-2.5 text-left text-navy hover:bg-slate-50 ${c.slug === course.slug ? "bg-[#eef4ff]" : ""}`}>
                        <span className="flex-1 text-sm font-semibold">{c.title}</span>
                        <span className="text-[13px] tabular-nums text-slate">{c.pct}%</span>
                      </button>
                    </div>
                  ))}
                </div>
              </>
            )}
          </div>
          <span className="flex flex-col items-end gap-0.5">
            <span className="font-display text-[22px] font-extrabold tabular-nums">{course.pct}%</span>
            <span className="text-xs text-slate">mastered</span>
          </span>
        </div>

        {folds && course.next && (
          <a href={`#u${course.next.unit_n}`} className="flex min-h-11 items-center justify-between gap-3 rounded-2xl border border-line bg-white px-4 py-2 text-sm text-navy hover:border-slate-300">
            <span className="min-w-0 truncate"><span className="font-bold text-blue-deep">Up next</span> · Unit {course.next.unit_n}: {course.next.unit_name}</span>
            <ArrowRight className="size-4 shrink-0 text-blue-deep" aria-hidden="true" />
          </a>
        )}

        {course.units.map((u) => {
          const dark = u.current;
          const shown = isShown(u.slug);
          const done = u.chapters.filter((c) => c.status === "mastered").length;
          return (
            <section key={u.slug} id={`u${u.n}`} className="flex scroll-mt-[90px] flex-col items-center max-[899px]:scroll-mt-[150px]" aria-labelledby={`u${u.n}-title`}>
              <div className={`flex w-full items-center justify-between gap-4 rounded-[20px] border px-5 py-[18px] ${dark ? "border-navy bg-navy text-white" : "border-line bg-white text-navy"}`}>
                <div className="flex min-w-0 flex-col gap-[3px]">
                  <span className={`text-xs font-bold tracking-[0.07em] ${dark ? "text-[#93c5fd]" : "text-blue-deep"}`}>
                    UNIT {u.n}{u.weight ? ` · ABOUT ${u.weight}% OF THE TEST` : ""}
                  </span>
                  <h2 id={`u${u.n}-title`} className="text-[22px] font-extrabold leading-[1.15] tracking-[-0.01em]">{u.name}</h2>
                </div>
                <Link to={paths.unit(course.slug, u.slug)} className={`inline-flex min-h-10 shrink-0 items-center gap-1.5 rounded-xl px-3.5 font-display text-sm font-bold ${dark ? "bg-white/12 text-white hover:bg-white/20" : "bg-[#eef4ff] text-blue-deep hover:bg-sky"}`}>
                  <NotebookText className="size-4" aria-hidden="true" />Guide
                </Link>
              </div>
              {folds && u.slug !== home && (
                <button type="button" onClick={() => toggle(u.slug)} aria-expanded={shown} aria-controls={`u${u.n}-chapters`}
                  className={`flex min-h-11 w-full cursor-pointer items-center justify-between gap-3 px-5 text-left text-[13px] font-semibold text-slate hover:text-navy ${shown ? "" : "mb-2"}`}>
                  <span>{plural(u.chapters.length, "chapter")} · {done ? `${done} mastered` : `${u.pct}%`}</span>
                  <span className="flex items-center gap-1 text-blue-deep">{shown ? "Hide" : "Show"}<ChevronDown className={`size-4 ${shown ? "rotate-180" : ""}`} aria-hidden="true" /></span>
                </button>
              )}
              {shown && (
              <ol id={`u${u.n}-chapters`} className="flex w-full flex-col items-center gap-[26px] pb-11 pt-9">
                {u.chapters.map((c) => {
                  const kind = KIND[c.status];
                  const v = NODE[kind];
                  const cur = kind === "c";
                  const x = XS[gi++ % XS.length] * k;
                  const isOpen = open === c.slug;
                  const { meta, cta } = nodeCopy(c, course.next, course.slug);
                  const size = cur ? 86 : 72;
                  const style: CSSProperties = {
                    width: size, height: size, background: v.bg, color: v.ink, border: v.border,
                    boxShadow: `0 6px 0 ${v.shadow}`, outline: cur ? "6px solid #dbe8fe" : undefined, outlineOffset: 5,
                  };
                  return (
                    <li key={c.slug} data-node className="relative list-none" style={{ transform: `translateX(${x}px)`, zIndex: isOpen ? 15 : cur ? 5 : 1, marginTop: cur ? 44 : 0 }}>
                      {cur && (
                        <>
                          <div className="absolute bottom-[calc(100%+14px)] left-1/2 -translate-x-1/2 whitespace-nowrap rounded-xl border-2 border-line bg-white px-3 py-1.5 font-display text-sm font-extrabold tracking-[0.04em] text-blue-deep">UP NEXT</div>
                          <div className="pointer-events-auto absolute top-1/2" style={{ width: narrow ? 84 : 118, height: narrow ? 84 : 118, marginTop: narrow ? -46 : -64, left: x >= 0 ? (narrow ? -98 : -150) : "calc(100% + 30px)" }}>
                            <Ace skin="student" mood="encouraging" name="path" intro="wave" className="size-full" />
                          </div>
                        </>
                      )}
                      <button type="button" aria-expanded={isOpen} aria-label={`${c.n} ${c.name}, ${statusSub(c.status, c.level)}`}
                        onClick={() => {
                          setOpen(isOpen ? null : c.slug);
                          AceEngine.emit(kind === "l" ? "shake" : kind === "d" ? "nod" : "perk", { target: "path" });
                        }}
                        style={style}
                        className="grid cursor-pointer place-items-center rounded-full p-0 transition-transform active:translate-y-1">
                        <v.Icon className={cur ? "size-[34px]" : "size-7"} strokeWidth={2.6} aria-hidden="true" />
                      </button>
                      {isOpen && (
                        <div className={`absolute left-1/2 top-[calc(100%+20px)] flex w-[270px] -translate-x-1/2 flex-col gap-1.5 rounded-[18px] border p-[18px] shadow-[0_20px_40px_-18px_rgba(16,28,56,0.45)] ${cur ? "border-blue-deep bg-blue-deep text-white" : "border-line bg-white text-navy"}`}>
                          <span className={`text-xs font-bold tracking-[0.06em] ${cur ? "text-blue-100" : "text-slate"}`}>CHAPTER {c.n}</span>
                          <span className="font-display text-[19px] font-extrabold leading-[1.2]">{c.name}</span>
                          <span className={`text-[13px] ${cur ? "text-blue-100" : "text-slate"}`}>{meta}</span>
                          <Link to={cta.to}
                            className={`mt-2 flex min-h-[46px] items-center justify-center rounded-xl font-display text-base font-bold ${kind === "l" ? "border border-line bg-white text-navy" : cur ? "bg-white text-navy shadow-[0_4px_0_#1b46a8]" : "bg-blue-deep text-white shadow-[0_4px_0_#1b46a8]"}`}>
                            {cta.label}
                          </Link>
                        </div>
                      )}
                    </li>
                  );
                })}
              </ol>
              )}
            </section>
          );
        })}
      </div>

      {wide && (
        <aside className="sticky top-7 flex flex-[0_0_300px] flex-col gap-3.5">
          <div className="flex flex-col gap-3.5 rounded-[20px] border border-line bg-white p-5">
            <div className="flex items-baseline justify-between">
              <span className="font-display text-base font-bold">Units</span>
              <span className="text-[13px] text-slate">{course.chapters_mastered} of {course.chapters} chapters</span>
            </div>
            {course.units.map((u) => (
              <a key={u.slug} href={`#u${u.n}`} className="flex flex-col gap-1.5 py-1 text-navy">
                <span className={`flex justify-between gap-2 text-sm ${u.current ? "font-bold" : "font-medium"}`}>
                  <span className="min-w-0">{u.name}</span>
                  <span className="font-medium tabular-nums text-slate">{u.pct}%</span>
                </span>
                <span className="h-1.5 overflow-hidden rounded-full bg-[#eef4ff]">
                  <span className={`block h-full rounded-full ${u.current ? "bg-blue-deep" : "bg-navy"}`} style={{ width: `${u.pct}%` }} />
                </span>
              </a>
            ))}
            <Link to={paths.course(course.slug)} className="flex items-center gap-1.5 border-t border-slate-100 pt-3 text-sm font-semibold">
              Course details<ArrowRight className="size-[15px]" aria-hidden="true" />
            </Link>
          </div>
          <div className="flex flex-wrap gap-4 px-1.5 text-xs text-slate">
            <span className="flex items-center gap-1.5"><span className="size-3 rounded-full bg-navy" />Mastered</span>
            <span className="flex items-center gap-1.5"><span className="size-3 rounded-full border-[3px] border-blue" />In progress</span>
            <span className="flex items-center gap-1.5"><span className="size-3 rounded-full border-2 border-line bg-white" />Not started</span>
          </div>
        </aside>
      )}
    </div>
  );
}

// ============================================================================================
// Course details
// ============================================================================================

export function CoursePage() {
  return (
    <AppShell role="student">
      <CourseDetails />
    </AppShell>
  );
}

const CARD: Record<ChapterRow["status"], string> = {
  mastered: "bg-navy text-white border border-navy",
  current: "bg-white text-navy border-2 border-blue-deep",
  in_progress: "bg-white text-navy border border-line",
  not_started: "bg-white text-navy border-[1.5px] border-dashed border-slate-300",
  locked: "bg-slate-100 text-slate-400 border border-line",
};

function CourseDetails() {
  const { course: slug } = useParams();
  const { data: c, error, notFound, reload } = useLoad(slug ?? null, () => courses.course(slug!));
  useTitle(c?.title);
  if (notFound) return <NotFound />;
  if (error) return <ErrorState title="Couldn't load this course" onRetry={reload} />;
  if (!c) return <Loading />;
  const n = c.next;
  return (
    <div className="flex flex-col gap-[22px]">
      <Crumbs items={[{ label: "Courses", to: `${paths.courses}?course=${c.slug}` }, { label: c.exam_label }, { label: c.title }]} />
      <section className="flex flex-wrap items-center gap-7 rounded-[18px] border border-line bg-white p-6">
        <div className="flex min-w-0 flex-[1_1_380px] flex-col gap-2.5">
          <h1 className="text-[34px] font-extrabold tracking-[-0.025em]">{c.title}</h1>
          <p className="max-w-[560px] leading-relaxed text-slate">
            {c.description} {plural(c.units.length, "unit")}, {plural(c.chapters, "chapter")}, {plural(c.counts.skills, "skill")} and {plural(c.lessons_total, "lesson")} so far
            {c.minutes_left ? `, with about ${c.minutes_left >= 90 ? `${Math.round(c.minutes_left / 60)} hours` : `${c.minutes_left} minutes`} of lessons left.` : "."}
          </p>
          <div className="mt-1 flex flex-wrap gap-[18px] text-[13px] text-slate-600">
            <span className="flex items-center gap-1.5"><span className="size-2.5 rounded-[3px] bg-navy" />{c.counts.mastered} mastered</span>
            <span className="flex items-center gap-1.5"><span className="size-2.5 rounded-[3px] bg-blue" />{c.counts.in_progress} in progress</span>
            <span className="flex items-center gap-1.5"><span className="size-2.5 rounded-[3px] bg-line" />{c.counts.not_started} not started</span>
          </div>
        </div>
        <div className="flex flex-[0_1_300px] flex-col gap-2">
          <div className="flex items-baseline justify-between">
            <span className="text-[13px] text-slate">Course mastery</span>
            <span className="font-display text-[32px] font-extrabold">{c.pct}%</span>
          </div>
          <ProgressBar mastered={c.mastered_pct} inProgress={c.learning_pct} label="Skills mastered and in progress" className="h-2.5" />
          <span className="text-xs text-slate">{c.lessons_done} of {plural(c.lessons_total, "lesson")} completed</span>
        </div>
      </section>

      <div className="flex flex-wrap items-start gap-5">
        <section className="flex min-w-0 flex-[3_1_640px] flex-col gap-3.5" aria-labelledby="map-title">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 id="map-title" className="text-xl font-extrabold">Course map</h2>
            <div className="flex flex-wrap gap-3.5 text-xs text-slate">
              <span className="flex items-center gap-[5px]"><span className="size-3 rounded bg-navy" />Mastered</span>
              <span className="flex items-center gap-[5px]"><span className="size-3 rounded border-2 border-blue-deep" />Current</span>
              <span className="flex items-center gap-[5px]"><span className="size-3 rounded border-[1.5px] border-dashed border-slate-400" />Not started</span>
              <span className="flex items-center gap-[5px]"><Lock className="size-3" aria-hidden="true" />Locked</span>
            </div>
          </div>
          <div className="grid grid-cols-[repeat(auto-fit,minmax(200px,1fr))] gap-3.5">
            {c.units.map((u) => (
              <div key={u.slug} className="flex flex-col gap-2">
                <Link to={paths.unit(c.slug, u.slug)} className="flex flex-col gap-0.5 border-b-2 border-navy px-1 pb-1.5 text-navy">
                  <span className="text-[11px] font-bold tracking-[0.06em] text-blue-deep">UNIT {u.n}{u.weight ? ` · ${u.weight}%` : ""}</span>
                  <span className="flex items-baseline justify-between gap-2">
                    <span className="font-display text-base font-bold leading-[1.2]">{u.name}</span>
                    <span className="text-xs font-semibold text-slate">{u.pct}%</span>
                  </span>
                </Link>
                {u.chapters.map((ch) => (
                  <Link key={ch.slug} to={chapterIn(c.slug, ch.slug)} className={`flex flex-col gap-2 rounded-xl px-3 py-[11px] ${CARD[ch.status]}`}>
                    <span className="flex items-start justify-between gap-1.5">
                      <span className="text-[13px] font-semibold leading-[1.3]">{ch.name}</span>
                      {ch.status === "locked" && <Lock className="size-3.5 shrink-0" aria-label="Locked" />}
                      {ch.status === "mastered" && <CircleCheck className="size-[15px] shrink-0" aria-hidden="true" />}
                    </span>
                    <span className="flex items-center justify-between gap-1.5">
                      <Segs level={ch.level} invert={ch.status === "mastered"} muted={ch.status === "locked"} />
                      <span className={`text-[11px] font-semibold ${ch.status === "mastered" ? "text-[#93c5fd]" : ch.status === "current" ? "text-blue-deep" : "text-slate"}`}>{statusSub(ch.status, ch.level)}</span>
                    </span>
                  </Link>
                ))}
              </div>
            ))}
          </div>
        </section>

        <aside className="flex min-w-0 flex-[1_1_280px] flex-col gap-3.5">
          {n ? (
            <div className="flex flex-col gap-2.5 rounded-2xl bg-blue-deep p-5 text-white">
              <span className="text-xs font-semibold text-blue-100">Recommended next</span>
              <span className="font-display text-xl font-bold leading-[1.25]">{n.resume ? "Finish: " : ""}{n.title}</span>
              <span className="text-[13px] text-blue-100">Lesson · {n.resume ? `${n.minutes_left} min left` : `about ${n.minutes} min`} · Unit {n.unit_n}, Chapter {n.chapter_n}</span>
              <Link to={paths.lesson(n.lesson)} className="mt-1.5 flex min-h-11 items-center justify-center rounded-xl bg-white font-display font-bold text-navy shadow-[0_3px_0_#1b46a8]">
                {n.resume ? "Resume lesson" : "Start lesson"}
              </Link>
            </div>
          ) : (
            <div className="flex flex-col gap-2 rounded-2xl border border-line bg-white p-5">
              <span className="font-display text-lg font-bold">You've done every lesson here so far</span>
              <span className="text-[13px] text-slate">New lessons are added often. Practice keeps your skills moving toward Mastered.</span>
            </div>
          )}
          {n && (
            <div className="flex flex-col gap-3 rounded-2xl border border-line bg-white p-[18px]">
              <h3 className="text-base font-bold">How this course is organized</h3>
              <dl className="flex flex-col text-[13px]">
                {[
                  ["Exam", c.exam_label],
                  ["Course", c.title],
                  ["Unit", n.unit_name],
                  ["Chapter", n.chapter_name],
                  ["Lesson", n.title],
                  ["Skill", n.skill],
                  ["Objective", n.objective],
                  ["Activity", "Lesson, check, practice"],
                ].map(([k, v], i, all) => (
                  <div key={k} className="flex gap-2.5 py-1.5">
                    <dt className="w-[84px] shrink-0 font-semibold text-slate-400">{k}</dt>
                    <dd className={i === all.length - 1 ? "font-semibold text-navy" : "text-slate-600"}>{v}</dd>
                  </div>
                ))}
              </dl>
            </div>
          )}
          <div className="flex flex-col gap-2 rounded-2xl border border-line bg-white p-[18px]">
            <h3 className="text-base font-bold">Course assessments</h3>
            {c.diagnostic ? (
              <Link to={`/app/results/${c.diagnostic.id}`} className="flex justify-between py-1.5 text-[13px] text-navy">
                <span>{c.exam_label} diagnostic</span>
                <span className="text-slate">{fmtDate(c.diagnostic.date, { month: "short", day: "numeric" })}{c.diagnostic.score ? ` · ${c.diagnostic.score}` : ""}</span>
              </Link>
            ) : (
              <Link to={`${paths.onboarding}?step=4`} className="flex justify-between py-1.5 text-[13px] text-navy">
                <span>{c.exam_label} diagnostic</span><span className="font-semibold text-blue-deep">Take test</span>
              </Link>
            )}
            {c.exam_label === "ACT" && (
              <Link to={paths.actTests} className="flex justify-between py-1.5 text-[13px] text-navy">
                <span>ACT practice tests</span><span className="font-semibold text-blue-deep">Full or by section</span>
              </Link>
            )}
            <p className="text-xs text-slate">Unit tests are on the way.</p>
          </div>
        </aside>
      </div>
    </div>
  );
}

// ============================================================================================
// Unit
// ============================================================================================

export function UnitPage() {
  return (
    <AppShell role="student">
      <UnitDetails />
    </AppShell>
  );
}

function ChapterListItem({ ch, course }: { ch: ChapterRow; course: string }) {
  const num = ch.n.split(".")[1];
  const box =
    ch.status === "mastered" ? <span className="grid size-9 shrink-0 place-items-center rounded-[10px] bg-navy text-white"><Check className="size-[18px]" strokeWidth={3} aria-hidden="true" /></span>
    : ch.status === "locked" ? <span className="grid size-9 shrink-0 place-items-center rounded-[10px] bg-slate-100 text-slate-400"><Lock className="size-4" aria-hidden="true" /></span>
    : <span className={`grid size-9 shrink-0 place-items-center rounded-[10px] font-display font-extrabold ${ch.status === "current" ? "bg-blue-deep text-white" : "bg-sky text-blue-deep"}`}>{num}</span>;
  const lessons = ch.lessons ? plural(ch.lessons, "lesson") : "Lessons coming soon";
  const sub =
    ch.status === "mastered" ? `${lessons}${ch.mastered_on ? ` · mastered ${fmtDate(ch.mastered_on, { month: "short", day: "numeric" })}` : ""}`
    : ch.status === "current" ? (ch.target_started ? `In progress · lesson ${ch.lesson_index} of ${ch.lessons}` : `Up next · lesson ${ch.lesson_index} of ${ch.lessons}`)
    : ch.status === "locked" ? "Locked: needs a prerequisite first"
    : ch.status === "in_progress" ? `${levelName(ch.level)} · ${ch.lessons ? `${ch.lessons_done} of ${lessons} done` : "lessons coming soon"}`
    : lessons;
  return (
    <Link to={chapterIn(course, ch.slug)} className={`flex items-center gap-4 rounded-[14px] bg-white p-4 text-navy hover:border-slate-300 ${ch.status === "current" ? "border-2 border-blue-deep" : "border border-line"}`}>
      {box}
      <span className="min-w-0 flex-1">
        <span className="block font-bold">{ch.n} {ch.name}</span>
        <span className={`text-[13px] ${ch.status === "current" ? "font-semibold text-blue-deep" : "text-slate"}`}>{sub}</span>
      </span>
      <Segs level={ch.level} size="md" muted={ch.status === "locked"} />
    </Link>
  );
}

function ObjectiveIcon({ level }: { level: number }) {
  if (level === 3) return <CircleCheck className="mt-px size-4 shrink-0 text-green-600" aria-label="Mastered" />;
  if (level > 0) return <CircleDot className="mt-px size-4 shrink-0 text-blue" aria-label="In progress" />;
  return <Circle className="mt-px size-4 shrink-0 text-slate-300" aria-label="Not started" />;
}

function UnitDetails() {
  const { unit: slug, course: from } = useParams();
  const { data: u, error, notFound, reload } = useLoad(slug ? `${from}/${slug}` : null, () => courses.unit(slug!, from));
  useTitle(u?.name);
  if (notFound) return <NotFound />;
  if (error) return <ErrorState title="Couldn't load this unit" onRetry={reload} />;
  if (!u) return <Loading />;
  // One objective per chapter, in chapter order; chapters without one are left out.
  const objectives = u.objectives
    .map((o, i) => ({ ...o, text: (o.text ?? "").trim(), key: u.chapters[i]?.slug ?? String(i) }))
    .filter((o) => o.text);
  return (
    <div className="flex flex-col gap-[22px]">
      <Crumbs items={[
        { label: "Courses", to: paths.forCourse(paths.courses, u.course.slug) },
        ...(u.course.slug ? [{ label: u.course.title, to: paths.forCourse(paths.courses, u.course.slug) }] : []),
        { label: `Unit ${u.n} · ${u.name}` },
      ]} />
      <section className="flex flex-wrap items-end justify-between gap-6">
        <div className="flex min-w-0 flex-[1_1_460px] flex-col gap-2.5">
          <p className="text-xs font-bold tracking-[0.06em] text-blue-deep">UNIT {u.n}{u.weight ? ` · ABOUT ${u.weight}% OF ${u.course.title.toUpperCase()}` : ` · ${u.course.title.toUpperCase()}`}</p>
          <h1 className="text-[38px] font-extrabold tracking-[-0.025em]">{u.name}</h1>
          <p className="max-w-[620px] leading-[1.65] text-slate-600">{u.description}</p>
        </div>
        <div className="flex flex-[0_1_280px] flex-col gap-2 rounded-2xl border border-line bg-white p-4">
          <div className="flex items-baseline justify-between">
            <span className="text-[13px] text-slate">Unit mastery</span>
            <span className="font-display text-[28px] font-extrabold">{u.pct}%</span>
          </div>
          <ProgressBar mastered={u.mastered_pct} inProgress={u.learning_pct} label="Unit mastery" />
          <span className="text-xs text-slate">{u.skills_mastered} of {plural(u.skills, "skill")} mastered · {u.lessons_done} of {plural(u.lessons_total, "lesson")}</span>
        </div>
      </section>
      <div className="flex flex-wrap items-start gap-5">
        <section className="flex min-w-0 flex-[2_1_560px] flex-col gap-2.5" aria-labelledby="chapters-title">
          <h2 id="chapters-title" className="mb-1 text-xl font-extrabold">Chapters</h2>
          {u.chapters.map((ch) => <ChapterListItem key={ch.slug} ch={ch} course={u.course.slug} />)}
          {u.code && bossUnits().includes(u.code) && (
            <Link to={`/app/games/boss-level?unit=${encodeURIComponent(u.code)}`} className="mt-1 flex items-center justify-between gap-3 rounded-2xl border border-line bg-white p-[18px] text-navy hover:border-blue-deep">
              <span className="flex flex-col gap-0.5">
                <span className="text-base font-bold">Unit review: Boss Level</span>
                <span className="text-sm text-slate-600">A game round with questions from this unit's skills.</span>
              </span>
              <span className="shrink-0 font-display text-sm font-bold text-blue-deep">Play</span>
            </Link>
          )}
        </section>
        <aside className="flex min-w-0 flex-[1_1_300px] flex-col gap-3.5">
          {objectives.length > 0 && (
            <div className="flex flex-col gap-2.5 rounded-2xl border border-line bg-white p-[18px]">
              <h3 className="text-base font-bold">Learning objectives</h3>
              <ul className="flex flex-col gap-2 text-sm leading-[1.45]">
                {objectives.map((o) => <li key={o.key} className="flex gap-2"><ObjectiveIcon level={o.level} />{o.text}</li>)}
              </ul>
            </div>
          )}
          <div className="flex flex-col gap-2.5 rounded-2xl border border-line bg-white p-[18px]">
            <h3 className="text-base font-bold">Prerequisites</h3>
            {u.prerequisites.length ? (
              u.prerequisites.map((p) => (
                <Link key={p.slug} to={paths.skill(p.slug)} className="flex items-center justify-between gap-2 text-sm text-navy">
                  {p.name}<LevelTag level={p.level} />
                </Link>
              ))
            ) : (
              <p className="text-sm leading-normal text-slate-600">Nothing from other units. Chapters in this unit build on each other, and the skill map shows how.</p>
            )}
            <Link to={paths.forCourse(paths.skills, u.course.slug)} className="text-[13px] font-semibold">View on skill map</Link>
          </div>
          <div className="flex flex-col gap-1 rounded-2xl border border-line bg-white p-[18px]">
            <h3 className="mb-1.5 text-base font-bold">Assessments</h3>
            {u.diagnostic ? (
              <Link to={`/app/results/${u.diagnostic.id}`} className="flex justify-between py-2 text-sm text-navy">
                <span>Diagnostic · {u.name}</span>
                <span className="font-semibold text-slate">{u.diagnostic.result[0]} of {u.diagnostic.result[1]} right</span>
              </Link>
            ) : (
              <p className="py-1 text-sm text-slate-600">Your diagnostic results for this unit will show here.</p>
            )}
            <p className="flex items-center gap-1.5 text-xs text-slate"><ClipboardCheck className="size-3.5" aria-hidden="true" />Unit tests are on the way.</p>
          </div>
        </aside>
      </div>
    </div>
  );
}

export function LevelTag({ level }: { level: number }) {
  return (
    <span className={`shrink-0 rounded-md px-[7px] py-0.5 text-xs font-semibold ${level === 3 ? "bg-line text-navy" : level > 0 ? "bg-sky text-blue-deep" : "bg-slate-100 text-slate"}`}>
      {levelName(level)}
    </span>
  );
}

// ============================================================================================
// Chapter (no design file yet: built in the Unit page's style)
// ============================================================================================

export function ChapterPage() {
  return (
    <AppShell role="student">
      <ChapterDetails />
    </AppShell>
  );
}

function ChapterDetails() {
  const { chapter: slug } = useParams();
  const from = useSearchParams()[0].get("course") ?? undefined;
  const { data: c, error, notFound, reload } = useLoad(slug ? `${from}/${slug}` : null, () => courses.chapter(slug!, from));
  useTitle(c?.name);
  if (notFound) return <NotFound />;
  if (error) return <ErrorState title="Couldn't load this chapter" onRetry={reload} />;
  if (!c) return <Loading />;
  const first = c.lessons.find((l) => l.status === "in_progress") ?? c.lessons.find((l) => l.status !== "done") ?? c.lessons[0];
  return (
    <div className="flex flex-col gap-[22px]">
      <Crumbs items={[
        { label: "Courses", to: paths.forCourse(paths.courses, c.course.slug) },
        ...(c.course.slug ? [{ label: c.course.title, to: paths.forCourse(paths.courses, c.course.slug) }] : []),
        { label: `Unit ${c.unit.n} · ${c.unit.name}`, to: paths.unit(c.course.slug, c.unit.slug) },
        { label: `${c.n} ${c.name}` },
      ]} />
      <section className="flex flex-wrap items-end justify-between gap-6">
        <div className="flex min-w-0 flex-[1_1_460px] flex-col gap-2.5">
          <p className="text-xs font-bold tracking-[0.06em] text-blue-deep">CHAPTER {c.n} · {c.unit.name.toUpperCase()}</p>
          <h1 className="text-[38px] font-extrabold leading-[1.1] tracking-[-0.025em]">{c.name}</h1>
          <p className="max-w-[620px] leading-[1.65] text-slate-600">{c.description}</p>
        </div>
        <div className="flex flex-[0_1_280px] flex-col gap-2.5 rounded-2xl border border-line bg-white p-4">
          <span className="text-[13px] text-slate">Chapter mastery</span>
          <span className="flex items-center gap-2.5"><Segs level={c.level} size="lg" muted={c.locked} /><span className="font-display text-xl font-extrabold">{c.locked ? "Locked" : levelName(c.level)}</span></span>
          {first && !c.locked && (
            <Link to={paths.lesson(first.slug)} className="btn btn-primary btn-sm mt-1">
              {first.status === "in_progress" ? "Continue lesson" : first.status === "done" ? "Review lesson" : "Start lesson"}
              <ArrowRight className="size-4" aria-hidden="true" />
            </Link>
          )}
        </div>
      </section>
      <div className="flex flex-wrap items-start gap-5">
        <section className="flex min-w-0 flex-[2_1_560px] flex-col gap-2.5" aria-labelledby="lessons-title">
          {c.locked && (
            <LockedCard
              title={`${c.n} ${c.name}`}
              prereqs={c.prerequisites.filter((p) => p.blocking).map((p) => ({ name: p.name, status: levelName(p.level), done: p.level > 0 }))}
              action={{ label: "See it on the skill map", to: paths.forCourse(paths.skills, c.course.slug) }}
            />
          )}
          <h2 id="lessons-title" className="mb-1 mt-1 text-xl font-extrabold">Lessons</h2>
          {c.lessons.length === 0 ? (
            <EmptyState title="Lessons for this chapter are being written" body="Your diagnostic answers and practice still count toward these skills, so nothing you do here is wasted." />
          ) : (
            c.lessons.map((l, i) => {
              const Icon = l.status === "done" ? CircleCheck : l.status === "in_progress" ? Play : Circle;
              return (
                <div key={l.slug} className={`flex items-center gap-4 rounded-[14px] bg-white p-4 ${l.status === "in_progress" ? "border-2 border-blue-deep" : "border border-line"}`}>
                  <Icon className={`size-[22px] shrink-0 ${l.status === "done" ? "text-green-600" : l.status === "in_progress" ? "text-blue-deep" : "text-slate-300"}`} aria-hidden="true" />
                  <span className="min-w-0 flex-1">
                    <span className="block font-bold">Lesson {i + 1}: {l.title}</span>
                    <span className="text-[13px] text-slate">
                      {l.minutes} min · {l.status === "done" ? "Completed" : l.status === "in_progress" ? `Step ${Math.min(l.step + 1, l.steps)} of ${l.steps}` : `${l.steps} steps`}
                    </span>
                  </span>
                  {!c.locked && (
                    <Link to={paths.lesson(l.slug)} className={`btn btn-sm ${l.status === "done" ? "btn-secondary" : "btn-primary"}`}>
                      {l.status === "done" ? "Review" : l.status === "in_progress" ? "Continue" : "Start"}
                    </Link>
                  )}
                </div>
              );
            })
          )}
          <div className="mt-2 flex flex-wrap justify-between gap-3 text-sm">
            {c.prev ? <Link to={chapterIn(c.course.slug, c.prev.slug)} className="font-semibold">← {c.prev.name}</Link> : <span />}
            {c.next && <Link to={chapterIn(c.course.slug, c.next.slug)} className="font-semibold">{c.next.name} →</Link>}
          </div>
        </section>
        <aside className="flex min-w-0 flex-[1_1_300px] flex-col gap-3.5">
          <div className="flex flex-col gap-2.5 rounded-2xl border border-line bg-white p-[18px]">
            <h3 className="text-base font-bold">Skills in this chapter</h3>
            {c.skills.map((s) => (
              <Link key={s.slug} to={paths.skill(s.slug)} className="flex items-center justify-between gap-2 text-sm font-semibold text-navy">
                {s.name}<Segs level={s.level} muted={s.status === "l"} />
              </Link>
            ))}
          </div>
          {c.objectives.length > 0 && (
            <div className="flex flex-col gap-2.5 rounded-2xl border border-line bg-white p-[18px]">
              <h3 className="text-base font-bold">You'll be able to</h3>
              <ul className="flex flex-col gap-2 text-sm leading-[1.45]">
                {c.objectives.map((o) => <li key={o} className="flex gap-2"><ObjectiveIcon level={c.level} />{o}</li>)}
              </ul>
            </div>
          )}
          <div className="flex flex-col gap-2.5 rounded-2xl border border-line bg-white p-[18px]">
            <h3 className="text-base font-bold">Prerequisites</h3>
            {c.prerequisites.length ? c.prerequisites.map((p) => (
              <Link key={p.slug} to={paths.skill(p.slug)} className="flex items-center justify-between gap-2 text-sm text-navy">{p.name}<LevelTag level={p.level} /></Link>
            )) : <p className="text-sm text-slate-600">None. You can start here.</p>}
            {c.unlocks.length > 0 && (
              <p className="border-t border-slate-100 pt-2.5 text-[13px] text-slate">
                <span className="font-semibold text-navy">Unlocks: </span>{c.unlocks.map((u) => u.name).join(", ")}
              </p>
            )}
          </div>
        </aside>
      </div>
    </div>
  );
}
