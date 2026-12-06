import { BookOpen, CircleCheck, CircleDot, Circle, ClipboardCheck, Clock, FileText, Gamepad2, Layers, PencilLine, type LucideIcon } from "lucide-react";
import { useEffect, type ReactNode } from "react";
import { Link, useLocation } from "react-router";
import { AppShell } from "../../components/app/AppShell";
import { CardSkeleton, ErrorState } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { NoStudent, NotShared, PrivacyNote, StudentSwitcher, useStudents } from "../../components/parent/common";
import { useLoad } from "../../lib/courses";
import { familyApi, shortDate, type Detail, type Link as FamilyLink } from "../../lib/family";
import { paths } from "../../routes";

const ACT_ICONS: Record<string, LucideIcon> = { "book-open": BookOpen, layers: Layers, "pencil-line": PencilLine, "gamepad-2": Gamepad2, "clipboard-check": ClipboardCheck };

export default function ParentStudent() {
  useTitle("My student");
  return (
    <AppShell role="parent">
      <Body />
    </AppShell>
  );
}

function Body() {
  const s = useStudents();
  if (s.error) return <ErrorState title="Couldn't load your students" onRetry={s.reload} />;
  if (!s.loaded) return <CardSkeleton />;
  if (!s.current) return <NoStudent />;
  return <Student key={s.current.id} link={s.current} switcher={<StudentSwitcher links={s.links} current={s.current} pick={s.pick} />} />;
}

function Box({ title, children, className = "", id }: { title: string; children: ReactNode; className?: string; id?: string }) {
  return (
    <section id={id} className={`flex min-w-0 scroll-mt-24 flex-col gap-2.5 rounded-2xl border border-line bg-white p-5 ${className}`}>
      <h2 className="text-lg font-extrabold">{title}</h2>
      {children}
    </section>
  );
}

function Student({ link, switcher }: { link: FamilyLink; switcher: ReactNode }) {
  const { data, error, reload } = useLoad(`detail:${link.id}`, () => familyApi.detail(link.id));
  const { hash } = useLocation();
  useEffect(() => {
    if (data && hash) document.getElementById(hash.slice(1))?.scrollIntoView({ block: "start" });
  }, [data, hash]);
  if (error) return <ErrorState title="Couldn't load progress" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  const name = data.student.name;
  return (
    <div className="flex flex-col gap-5">
      {switcher}
      <section className="flex flex-wrap items-center gap-4">
        <span className="grid size-16 place-items-center rounded-full bg-[#dbe8fe] font-display text-[22px] font-extrabold text-blue-deep">{data.student.initials}</span>
        <div className="min-w-0 flex-[1_1_300px]">
          <h1 className="text-[32px] font-extrabold tracking-[-0.025em]">{data.student.full_name}</h1>
          <p className="mt-1 text-slate">{data.meta}</p>
        </div>
        <Link to={`${paths.parentReports}?s=${link.id}`} className="btn btn-secondary btn-sm"><FileText className="size-4" aria-hidden="true" />Latest report</Link>
      </section>

      {data.stats.length > 0 && (
        <section className="grid grid-cols-[repeat(auto-fit,minmax(160px,1fr))] gap-3">
          {data.stats.map((s) => (
            <div key={s.label} className="rounded-2xl border border-line bg-white p-4">
              <p className="text-[13px] text-slate">{s.label}</p>
              <p className="mt-1 font-display text-[26px] font-extrabold">{s.value}</p>
            </div>
          ))}
        </section>
      )}

      <div className="flex flex-wrap items-stretch gap-4">
        <Box title="Study history" className="flex-[1.4_1_420px]">
          {data.history ? <History h={data.history} /> : <NotShared what="study time" name={name} />}
        </Box>
        <Box title="Assessment results" className="flex-[1_1_320px]">
          {!data.tests ? <NotShared what="practice test results" name={name} />
            : data.tests.length ? (
              <>
                {data.tests.map((t, i) => (
                  <div key={i} className="flex justify-between gap-3 border-b border-slate-100 py-2.5 text-sm last:border-0">
                    <span><strong>{t.name}</strong><span className="block text-xs text-slate">{shortDate(`${t.date}T12:00:00`)}</span></span>
                    <span className="text-right"><strong>{t.range}</strong>
                      {t.change !== null && <span className={`block text-xs font-semibold ${t.change >= 0 ? "text-green-600" : "text-red-600"}`}>{t.change >= 0 ? "+" : "−"}{Math.abs(t.change)}</span>}
                    </span>
                  </div>
                ))}
                <p className="mt-auto text-xs text-slate-400">Practice scores are estimates, not official scores.</p>
              </>
            ) : <p className="text-sm text-slate">No practice tests yet.</p>}
        </Box>
      </div>

      <div className="flex flex-wrap items-stretch gap-4">
        <Box title="Strengths" className="flex-[1_1_300px]">
          {!data.strengths ? <NotShared what="course and skill progress" name={name} />
            : data.strengths.length ? data.strengths.map((r) => <Row key={r.name} name={r.name} pct={r.pct} tone="text-green-600" />)
              : <p className="text-sm text-slate">Units show up here at 70% or higher on medium and hard questions (with at least 3 answered).</p>}
        </Box>
        <Box title="Areas to improve" className="flex-[1_1_300px]">
          {!data.areas ? <NotShared what="areas needing attention" name={name} />
            : data.areas.length ? data.areas.map((r) => <Row key={r.name} name={r.name} pct={r.pct} tone="text-red-600" />)
              : <p className="text-sm text-slate">No unit is below 70% right now.</p>}
        </Box>
        <Box title="Goals and milestones" className="flex-[1_1_300px]">
          {data.goals ? <Goals g={data.goals} /> : <NotShared what="goals and milestones" name={name} />}
        </Box>
      </div>

      <section id="activity" className="scroll-mt-24 overflow-hidden rounded-2xl border border-line bg-white">
        <h2 className="border-b border-line px-5 py-4 text-lg font-extrabold">Learning activity</h2>
        {!data.activity ? <div className="px-5 py-4"><NotShared what="course and skill progress" name={name} /></div>
          : data.activity.length ? data.activity.map((a, i) => {
            const Icon = ACT_ICONS[a.icon] ?? BookOpen;
            return (
              <div key={i} className="flex items-center gap-3 border-b border-slate-100 px-5 py-3 text-sm last:border-0">
                <span className="w-[68px] shrink-0 text-xs text-slate">{a.when}</span>
                <Icon className="size-4 shrink-0 text-blue-deep" aria-hidden="true" />
                <span className="min-w-0">{a.text}</span>
              </div>
            );
          }) : <p className="px-5 py-4 text-sm text-slate">No activity in the last three weeks.</p>}
      </section>
      <PrivacyNote name={name} shared={data.shared} />
    </div>
  );
}

function Row({ name, pct, tone }: { name: string; pct: number; tone: string }) {
  return <p className="flex justify-between gap-3 text-sm"><span>{name}</span><span className={`font-bold ${tone}`}>{pct}%</span></p>;
}

function History({ h }: { h: NonNullable<Detail["history"]> }) {
  const W = 560, H = 160, base = 140;
  const max = Math.max(h.goal_minutes * 1.15, ...h.weeks.map((w) => w.minutes), 60);
  const y = (m: number) => base - (m / max) * 120;
  const goalY = y(h.goal_minutes);
  const hours = (m: number) => (m >= 60 ? `${Math.floor(m / 60)}h${m % 60 ? ` ${m % 60}m` : ""}` : `${m}m`);
  return (
    <>
      <svg viewBox={`0 0 ${W} ${H}`} className="h-auto w-full" role="img" aria-label={`Weekly study time for the last ${h.weeks.length} weeks: ${h.weeks.map((w) => `${w.label} ${hours(w.minutes)}`).join(", ")}`}>
        <line x1="0" y1={base} x2={W} y2={base} stroke="#e2e8f0" />
        {h.weeks.map((w, i) => {
          const x = 20 + i * 78;
          const top = w.minutes ? y(w.minutes) : base - 3;
          const fill = w.current ? "#2563eb" : w.minutes >= h.goal_minutes ? "#3478f6" : "#93c5fd";
          return (
            <g key={w.start}>
              <rect x={x} y={top} width="48" height={base - top} rx="6" fill={w.minutes ? fill : "#e2e8f0"}><title>{`${w.label}: ${hours(w.minutes)}`}</title></rect>
              {w.minutes > 0 && <text x={x + 24} y={top - 6} textAnchor="middle" fontSize="11" fill="#475569">{hours(w.minutes)}</text>}
            </g>
          );
        })}
        <line x1="0" y1={goalY} x2={W} y2={goalY} stroke="#94a3b8" strokeDasharray="4 5" />
        <text x="4" y={goalY - 6} fontSize="11" fill="#64748b">Goal {hours(h.goal_minutes)}</text>
      </svg>
      <div className="grid grid-cols-7 text-center text-[11px] text-slate">
        {h.weeks.map((w) => <span key={w.start} className={w.current ? "font-bold text-navy" : ""}>{w.label}</span>)}
      </div>
    </>
  );
}

function Goals({ g }: { g: NonNullable<Detail["goals"]> }) {
  return (
    <>
      {g.steps.map((s) => (
        <p key={s.title} className="flex items-center gap-2 text-sm">
          {s.done ? <CircleCheck className="size-4 shrink-0 text-green-600" aria-hidden="true" /> : s.next ? <CircleDot className="size-4 shrink-0 text-blue-deep" aria-hidden="true" /> : <Circle className="size-4 shrink-0 text-slate-300" aria-hidden="true" />}
          <span>{s.title}{s.date ? ` · ${shortDate(`${s.date}T12:00:00`)}` : s.progress && !s.done ? ` · ${s.progress}` : ""}</span>
        </p>
      ))}
      {g.test && <p className="flex items-center gap-2 text-sm"><CircleDot className="size-4 shrink-0 text-amber-500" aria-hidden="true" />{g.test.title} · {shortDate(`${g.test.date}T12:00:00`)}</p>}
      <p className="flex items-center gap-2 text-sm"><Clock className="size-4 shrink-0 text-blue-deep" aria-hidden="true" />Weekly goal {g.weekly.goal_label} · {g.weekly.pct}% this week</p>
    </>
  );
}
