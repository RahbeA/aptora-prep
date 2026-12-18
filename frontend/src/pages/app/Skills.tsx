import { Check, CircleCheck, CircleDot, BookOpen, Lock, X, Circle } from "lucide-react";
import { useState } from "react";
import { Link, useParams, useSearchParams } from "react-router";
import { Ace } from "../../components/Ace";
import { AppShell } from "../../components/app/AppShell";
import { SectionTabs } from "../../components/app/SectionTabs";
import { CardSkeleton, ErrorState } from "../../components/ds/feedback";
import { Crumbs, Segs, useTitle } from "../../components/learn/bits";
import { courses, levelName, useLoad, type MapNode, type SkillMap } from "../../lib/courses";
import { paths } from "../../routes";
import NotFound from "../NotFound";
import { LevelTag } from "./Learn";

// ============================================================================================
// Skill map
// ============================================================================================

export function SkillsPage() {
  return (
    <AppShell role="student">
      <div className="flex flex-col gap-5">
        <SectionTabs group="progress" />
        <SkillMapBody />
      </div>
    </AppShell>
  );
}

const STATUS: Record<MapNode["status"], string> = { m: "Mastered", p: "Proficient", f: "Familiar", n: "Not started", l: "Locked" };
const RY = 120, PY = 24, NH = 72;

function SkillMapBody() {
  const [params, setParams] = useSearchParams();
  const course = params.get("course") ?? "";
  const { data, error, reload } = useLoad(`map:${course}`, () => courses.skillMap(course || undefined));
  const [sel, setSel] = useState<string | null>(null);
  useTitle("Skill map");
  if (error) return <ErrorState title="Couldn't load the skill map" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  const selected = data.nodes.find((n) => n.slug === sel) ?? data.nodes.find((n) => n.slug === data.selected) ?? data.nodes[0];
  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <Ace skin="student" mood="curious" intro="glance" name="page" className="size-[60px] shrink-0" />
          <div>
            <h1 className="text-[34px] font-extrabold tracking-[-0.025em]">Skill map</h1>
            <p className="mt-1.5 text-slate">{data.course.title}. Start at the top. Each line leads from a prerequisite down to the skill it unlocks.</p>
          </div>
        </div>
        <div className="flex flex-wrap gap-2" role="group" aria-label="Course">
          {data.courses.map((c) => {
            const on = c.slug === data.course.slug;
            return (
              <button key={c.slug} type="button" aria-pressed={on} onClick={() => (setSel(null), setParams({ course: c.slug }))}
                className={`cursor-pointer rounded-[9px] border px-3 py-[7px] text-[13px] font-semibold ${on ? "border-navy bg-navy text-white" : "border-line bg-white text-slate-600 hover:border-slate-300"}`}>
                {c.title}
              </button>
            );
          })}
        </div>
      </div>
      <div className="flex flex-wrap gap-4 text-xs text-slate-600">
        <span className="flex items-center gap-1.5"><span className="size-3.5 rounded bg-navy" />Mastered · {data.counts.mastered}</span>
        <span className="flex items-center gap-1.5"><span className="size-3.5 rounded border-2 border-blue bg-white" />Learning · {data.counts.learning}</span>
        <span className="flex items-center gap-1.5"><span className="size-3.5 rounded border-[1.5px] border-dashed border-slate-400 bg-white" />Not started · {data.counts.not_started}</span>
        <span className="flex items-center gap-1.5"><span className="size-3.5 rounded border border-line bg-slate-100" />Locked · {data.counts.locked}</span>
      </div>
      <div className="flex flex-wrap items-start gap-4">
        <div className="min-w-0 flex-[3_1_560px] overflow-x-auto rounded-[18px] border border-line bg-white bg-[radial-gradient(rgba(52,120,246,0.12)_1.2px,transparent_1.2px)] bg-size-[22px_22px]">
          <Graph data={data} selected={selected?.slug} onSelect={setSel} />
        </div>
        {selected && <Detail n={selected} />}
      </div>
    </>
  );
}

function Graph({ data, selected, onSelect }: { data: SkillMap; selected?: string; onSelect: (s: string) => void }) {
  const H = PY * 2 + Math.max(0, data.rows - 1) * RY + NH;
  const by = Object.fromEntries(data.nodes.map((n) => [n.slug, n]));
  const lanes = [0, 1, 2, 3].map((l) => data.nodes.find((n) => n.lane === l)?.unit ?? "");
  return (
    <div className="min-w-[600px]">
    <div className="grid grid-cols-4 border-b border-line bg-white/80 text-[11px] font-bold uppercase tracking-[0.06em] text-slate">
      {lanes.map((u, i) => <span key={i} className="px-3.5 py-2.5">{u}</span>)}
    </div>
    <div className="relative" style={{ height: H }}>
      <svg viewBox={`0 0 400 ${H}`} preserveAspectRatio="none" width="100%" height={H} className="absolute inset-0" aria-hidden="true">
        {data.edges.map((e) => {
          const a = by[e.from], b = by[e.to];
          const x1 = a.lane * 100 + 50, y1 = PY + a.row * RY + NH, x2 = b.lane * 100 + 50, y2 = PY + b.row * RY, my = (y1 + y2) / 2;
          const done = a.level >= 1;
          return (
            <path key={`${e.from}-${e.to}`} d={`M${x1} ${y1} C${x1} ${my} ${x2} ${my} ${x2} ${y2}`} fill="none"
              stroke={done ? "#3478f6" : "#cbd5e1"} strokeWidth={done ? 2 : 1.5} strokeDasharray={b.status === "l" ? "4 4" : undefined} vectorEffect="non-scaling-stroke" />
          );
        })}
      </svg>
      <ul>
        {data.nodes.map((n) => {
          const on = n.slug === selected;
          const m = n.status === "m", l = n.status === "l";
          const border = on ? "border-[3px] border-streak" : m ? "border border-navy" : l ? "border border-line" : n.status === "n" ? "border-[1.5px] border-dashed border-slate-400" : "border-2 border-blue";
          return (
            <li key={n.slug} className="absolute" style={{ left: `calc(${n.lane * 25}% + 6px)`, top: PY + n.row * RY, width: "calc(25% - 12px)", height: NH }}>
              <button type="button" onClick={() => onSelect(n.slug)} aria-pressed={on} aria-label={`${n.name}, ${STATUS[n.status]}`}
                className={`flex size-full cursor-pointer flex-col justify-between rounded-[14px] px-3 py-2.5 text-left ${border} ${m ? "bg-navy text-white" : l ? "bg-slate-100 text-slate-400" : "bg-white text-navy"} ${on ? "shadow-[0_10px_24px_-12px_rgba(16,28,56,0.5)]" : ""}`}>
                <span className="flex justify-between gap-1.5 text-[13px] font-semibold leading-tight">
                  <span className="line-clamp-2">{n.name}</span>
                  {l && <Lock className="size-[13px] shrink-0" aria-hidden="true" />}
                </span>
                <span className="flex items-center justify-between">
                  <Segs level={n.level} size="xs" invert={m} muted={l} />
                  <span className={`text-[11px] font-bold ${m ? "text-[#93c5fd]" : "text-slate"}`}>{l ? "" : `${n.pct}%`}</span>
                </span>
              </button>
            </li>
          );
        })}
      </ul>
    </div>
    </div>
  );
}

function Detail({ n }: { n: MapNode }) {
  const cta =
    n.status === "l" ? { label: "See what unlocks it", to: paths.skill(n.slug) }
    : n.lesson && n.level === 0 ? { label: n.current ? "Continue learning" : "Start the lesson", to: paths.lesson(n.lesson) }
    : n.level >= 1 ? { label: n.level === 3 ? "Review with practice" : "Practice this skill", to: `${paths.practice}?skill=${n.slug}` }
    : { label: "Open skill", to: paths.skill(n.slug) };
  return (
    <aside className="sticky top-5 flex min-w-0 flex-[1_1_280px] flex-col gap-3.5 rounded-[18px] border border-line bg-white p-5" aria-live="polite">
      <p className="text-xs font-semibold text-blue-deep">{n.unit}</p>
      <h2 className="text-[22px] font-extrabold leading-[1.2]">{n.name}</h2>
      <div className="flex items-center gap-2.5">
        <Segs level={n.level} size="md" muted={n.status === "l"} />
        <span className="text-sm font-bold">{STATUS[n.status]}{n.current && n.status !== "l" ? (n.level ? " · learning now" : " · up next") : ""}</span>
        {n.status !== "l" && <span className="text-[13px] text-slate">{n.pct}% of mastery</span>}
      </div>
      <p className="text-sm leading-[1.55] text-slate-600">{n.description}</p>
      <div className="flex flex-col gap-1.5 text-[13px]">
        <span className="font-bold">Requires</span>
        <span className="text-slate">{n.requires.join(", ") || "None"}</span>
        <span className="mt-1.5 font-bold">Unlocks</span>
        <span className="text-slate">{n.unlocks.join(", ") || "Nothing yet"}</span>
      </div>
      <div className="mt-1 flex flex-col gap-2">
        <Link to={cta.to} className="btn btn-primary min-h-11">{cta.label}</Link>
        <Link to={paths.skill(n.slug)} className="btn btn-secondary min-h-[42px] text-sm">Skill details</Link>
      </div>
    </aside>
  );
}

// ============================================================================================
// Skill
// ============================================================================================

export function SkillPage() {
  return (
    <AppShell role="student">
      <SkillDetails />
    </AppShell>
  );
}

const DIFF_COLOR = { easy: "text-green-600", medium: "text-amber-600", hard: "text-red-600" } as const;

function SkillDetails() {
  const { skill: slug } = useParams();
  const { data: s, error, notFound, reload } = useLoad(slug ?? null, () => courses.skill(slug!));
  useTitle(s?.name);
  if (notFound) return <NotFound />;
  if (error) return <ErrorState title="Couldn't load this skill" onRetry={reload} />;
  if (!s) return <CardSkeleton />;
  const perf = s.performance;
  return (
    <div className="flex flex-col gap-5">
      <Crumbs items={[{ label: "Skill map", to: paths.forCourse(paths.skills, s.course.slug) }, { label: `${s.course.title} · ${s.unit}` }]} />
      <section className="flex flex-wrap gap-6 rounded-[18px] border border-line bg-white p-6">
        <div className="flex min-w-0 flex-[1_1_420px] flex-col gap-2.5">
          <div className="flex flex-wrap gap-2">
            <span className="rounded-md bg-sky px-2 py-[3px] text-xs font-semibold text-blue-deep">{s.course.title}</span>
            <span className="rounded-md bg-slate-100 px-2 py-[3px] text-xs font-semibold text-slate-600">{s.unit}</span>
          </div>
          <h1 className="text-[34px] font-extrabold tracking-[-0.025em]">{s.name}</h1>
          <p className="leading-[1.65] text-slate-600">{s.description}</p>
        </div>
        <div className="flex flex-[0_1_320px] flex-col gap-3">
          <div className="flex items-center gap-2.5">
            <Segs level={s.level} size="lg" muted={s.locked} />
            <span className="font-display text-xl font-extrabold">{s.locked ? "Locked" : levelName(s.level)}</span>
          </div>
          {s.next_level ? (
            <>
              <p className="text-[13px] font-bold">To reach {s.next_level}</p>
              <ul className="flex flex-col gap-2 text-[13px]">
                {s.requirements.map((r) => (
                  <li key={r.label} className="flex items-center gap-2">
                    {r.done ? <CircleCheck className="size-4 shrink-0 text-green-600" aria-label="Done" /> : <CircleDot className="size-4 shrink-0 text-blue" aria-label="Not yet" />}
                    {r.label}
                    {r.progress && <strong className="ml-auto tabular-nums">{r.progress}</strong>}
                  </li>
                ))}
              </ul>
            </>
          ) : (
            <p className="text-[13px] text-slate-600">Mastered. Practice now and then to keep it sharp.</p>
          )}
        </div>
      </section>

      <div className="flex flex-wrap items-start gap-4">
        <div className="flex min-w-0 flex-[2_1_520px] flex-col gap-4">
          <section className="flex flex-col gap-3 rounded-2xl border border-line bg-white p-5">
            <h2 className="text-lg font-extrabold">Learning objectives</h2>
            <ul className="flex list-disc flex-col gap-2 pl-5 leading-[1.55] text-slate-700">{s.objectives.map((o) => <li key={o}>{o}</li>)}</ul>
          </section>
          <section className="flex flex-col gap-3.5 rounded-2xl border border-line bg-white p-5" aria-labelledby="perf-title">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 id="perf-title" className="text-lg font-extrabold">Previous performance</h2>
              {perf.attempts > 0 && <span className="text-[13px] text-slate">{perf.attempts} attempt{perf.attempts === 1 ? "" : "s"} · {Math.round((100 * perf.correct) / perf.attempts)}% correct</span>}
            </div>
            {perf.attempts === 0 ? (
              <p className="text-sm text-slate-600">No answers on this skill yet. Your diagnostic, lesson checks and practice will all show up here.</p>
            ) : (
              <>
                <div className="flex flex-wrap gap-1.5" role="list" aria-label="Recent answers, oldest first">
                  {perf.recent.map((ok, i) => (
                    <span key={i} role="listitem" className={`grid size-[26px] place-items-center rounded-[7px] ${ok ? "bg-green-100 text-green-600" : "bg-red-100 text-red-600"}`}>
                      {ok ? <Check className="size-3.5" strokeWidth={3} aria-label="Correct" /> : <X className="size-3.5" strokeWidth={3} aria-label="Incorrect" />}
                    </span>
                  ))}
                </div>
                <div className="grid grid-cols-3 gap-2.5">
                  {(["easy", "medium", "hard"] as const).map((d) => (
                    <div key={d} className="rounded-xl bg-canvas p-3">
                      <p className="text-xs capitalize text-slate">{d}</p>
                      <p className="mt-0.5 font-display text-xl font-extrabold tabular-nums">{perf.by_difficulty[d][0]} / {perf.by_difficulty[d][1]}</p>
                    </div>
                  ))}
                </div>
              </>
            )}
          </section>
          {s.questions.length > 0 && (
            <section className="flex flex-col gap-1 rounded-2xl border border-line bg-white p-5" aria-labelledby="q-title">
              <h2 id="q-title" className="mb-2 text-lg font-extrabold">Questions you've answered</h2>
              <ul>
                {s.questions.map((q, i) => (
                  <li key={i} className="flex items-center gap-3 border-b border-slate-100 py-3 text-sm last:border-0">
                    <span className="min-w-0 flex-1">{q.prompt}<span className="block text-xs text-slate">{q.source}</span></span>
                    <span className={`text-xs font-semibold capitalize ${DIFF_COLOR[q.difficulty]}`}>{q.difficulty}</span>
                    {q.correct ? <Check className="size-4 text-green-600" aria-label="Correct" /> : <X className="size-4 text-red-600" aria-label="Incorrect" />}
                  </li>
                ))}
              </ul>
            </section>
          )}
        </div>
        <aside className="flex min-w-0 flex-[1_1_280px] flex-col gap-4">
          <div className="flex flex-col gap-3 rounded-2xl bg-navy p-5 text-white">
            <span className="text-xs font-semibold text-[#93c5fd]">Recommended next steps</span>
            {s.next_steps.filter((st) => !st.label.startsWith("Practice")).map((st, i) => (
              <Link key={st.label} to={st.to} className="flex items-center gap-2.5 text-sm text-white hover:text-blue-100">
                <span className="grid size-6 shrink-0 place-items-center rounded-full border-[1.5px] border-[#93c5fd] text-xs font-bold">{i + 1}</span>{st.label}
              </Link>
            ))}
            {!s.next_steps.some((st) => !st.label.startsWith("Practice")) && (
              <span className="text-sm text-slate-300">{s.level ? "Practice is what moves this skill up a level now." : "Start with practice to see where you are."}</span>
            )}
            <Link to={`${paths.practice}?skill=${s.slug}`} className="btn btn-primary mt-1 min-h-11">Practice this skill</Link>
          </div>
          <div className="flex flex-col gap-2.5 rounded-2xl border border-line bg-white p-[18px]">
            <h3 className="text-base font-bold">Prerequisites</h3>
            {s.prerequisites.length ? s.prerequisites.map((p) => (
              <Link key={p.slug} to={paths.skill(p.slug)} className="flex items-center justify-between gap-2 text-sm text-navy">{p.name}<LevelTag level={p.level} /></Link>
            )) : <p className="text-sm text-slate-600">None. You can start here.</p>}
            {s.unlocks.length > 0 && (
              <>
                <h3 className="mt-2 text-base font-bold">Unlocks</h3>
                {s.unlocks.map((u) => <Link key={u.slug} to={paths.skill(u.slug)} className="flex items-center justify-between gap-2 text-sm text-navy">{u.name}<LevelTag level={u.level} /></Link>)}
              </>
            )}
          </div>
          <div className="flex flex-col gap-2.5 rounded-2xl border border-line bg-white p-[18px]">
            <h3 className="text-base font-bold">Lessons</h3>
            {s.lessons.length ? s.lessons.map((l) => (
              <Link key={l.slug} to={paths.lesson(l.slug)} className="flex items-center gap-2 text-sm">
                {l.status === "done" ? <CircleCheck className="size-[15px] text-green-600" aria-hidden="true" /> : l.status === "in_progress" ? <BookOpen className="size-[15px]" aria-hidden="true" /> : <Circle className="size-[15px] text-slate-300" aria-hidden="true" />}
                {l.title}<span className="ml-auto text-xs text-slate">{l.minutes} min</span>
              </Link>
            )) : <p className="text-sm text-slate-600">Lessons for this skill are being written.</p>}
            {s.chapter && <Link to={paths.chapter(s.chapter)} className="text-[13px] font-semibold">Open the chapter</Link>}
          </div>
        </aside>
      </div>
    </div>
  );
}
