import { Award, BookOpen, Check, CircleDashed, ClipboardCheck, Crosshair, Flag, Flame, Footprints, Gamepad2, Layers, Lock, RotateCcw, Target, Trash2, TrendingUp, Trophy, Zap } from "lucide-react";
import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router";
import { Ace } from "../../components/Ace";
import { AppShell } from "../../components/app/AppShell";
import { KnowledgeProgress } from "../../components/app/KnowledgeProgress";
import { SectionTabs } from "../../components/app/SectionTabs";
import { CardSkeleton, Dialog, ErrorState } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { useLoad } from "../../lib/courses";
import { fmtDate, learning, loadSummary, useSummary } from "../../lib/learning";
import { days, progressApi, type Achievements, type Goals, type ProgressData } from "../../lib/progress";
import { paths } from "../../routes";

// ============================================================================================
// Progress overview
// ============================================================================================

export default function ProgressPage() {
  return (
    <AppShell role="student">
      <div className="mx-auto flex w-full max-w-[880px] flex-col gap-5">
        <SectionTabs group="progress" />
        <ProgressBody />
      </div>
    </AppShell>
  );
}

function ProgressBody() {
  const { data: summary } = useSummary();
  const primary = summary?.exam === "act" ? "act" : "sat";
  const [exam, setExam] = useState<"sat" | "act" | null>(null);
  const ex = exam ?? primary;
  const { data, error, reload } = useLoad(`progress:${ex}`, () => progressApi.progress(ex));
  useTitle("Progress");
  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-[clamp(28px,3.6vw,38px)] font-extrabold tracking-[-0.025em]">Progress</h1>
        <div role="tablist" aria-label="Exam" className="flex rounded-xl bg-slate-100 p-1">
          {(["sat", "act"] as const).map((e) => (
            <button key={e} type="button" role="tab" aria-selected={ex === e} onClick={() => setExam(e)}
              className={`cursor-pointer rounded-[9px] px-[18px] py-2 text-sm font-bold ${ex === e ? "bg-white text-navy shadow-[0_1px_3px_rgba(16,28,56,0.12)]" : "text-slate"}`}>{e.toUpperCase()}</button>
          ))}
        </div>
      </div>
      {error ? <ErrorState title="Couldn't load your progress" onRetry={reload} /> : !data ? <CardSkeleton /> : <ProgressView d={data} />}
    </>
  );
}

const color = (v: number) => (v >= 75 ? "bg-navy" : v >= 60 ? "bg-blue" : "bg-streak");
const heat = (m: number | null) => (m === null ? "bg-transparent" : m === 0 ? "bg-slate-100" : m < 15 ? "bg-[#bfd6fd]" : m < 30 ? "bg-blue" : "bg-navy");

function ProgressView({ d }: { d: ProgressData }) {
  const s = d.score;
  return (
    <>
      {s ? <ScoreTrack d={d} /> : (
        <section className="flex flex-wrap items-center gap-5 rounded-3xl border-[1.5px] border-dashed border-slate-300 bg-white p-8">
          <Ace skin="student" mood="curious" intro="glance" className="size-[90px] shrink-0" />
          <div className="flex flex-[1_1_260px] flex-col gap-1.5">
            <span className="font-display text-[22px] font-extrabold">No {d.exam_label} score yet</span>
            <span className="text-sm leading-normal text-slate">Take the {d.exam_label} diagnostic to get a starting score.</span>
          </div>
          <Link to={paths.assessments} className="btn btn-primary min-h-12">Take the {d.exam_label} diagnostic</Link>
        </section>
      )}

      <KnowledgeProgress exam={d.exam} hasScore={!!s} />

      {d.cards.length > 0 && (
        <div className="grid grid-cols-[repeat(auto-fit,minmax(min(100%,240px),1fr))] gap-3">
          {d.cards.map((c) => {
            const meta = { best: ["Strongest area", TrendingUp, "text-green-600", "See skills", `${paths.skills}?course=${d.sections[0]?.course}`],
              focus: ["Focus next", Crosshair, "text-amber-600", "Practice it", paths.practice], new: ["Not started", CircleDashed, "text-slate", "Open courses", paths.courses] }[c.kind] as [string, typeof Flag, string, string, string];
            const [kicker, Icon, ink, cta, to] = meta;
            return (
              <Link key={c.kind} to={c.kind === "focus" && c.course ? `${paths.skills}?course=${c.course}` : to} className="flex flex-col gap-2.5 rounded-[20px] border border-line bg-white p-[18px] text-navy hover:border-[#93c5fd]">
                <span className={`flex items-center gap-2 text-[13px] font-semibold ${ink}`}><Icon className="size-4" aria-hidden="true" />{kicker}</span>
                <span className="font-display text-[21px] font-extrabold leading-[1.2]">{c.title}</span>
                <span className="text-[13px] leading-normal text-slate">{c.desc}</span>
                <span className="mt-auto text-[13px] font-semibold text-blue-deep">{c.kind === "focus" ? "See its skills" : cta}</span>
              </Link>
            );
          })}
        </div>
      )}

      <section className="flex flex-wrap items-center gap-7 rounded-[20px] border border-line bg-white p-[22px]">
        <Link to={paths.goals} className="flex min-w-[200px] flex-[0_1_220px] flex-col gap-3 text-navy">
          <span className="flex items-center gap-3">
            <span className="grid size-14 shrink-0 place-items-center rounded-[18px] bg-[#fff7ea] text-[#ea8a0c]"><Flame className="size-[30px]" aria-hidden="true" /></span>
            <span className="flex flex-col"><span className="font-display text-[34px] font-extrabold leading-none">{days(d.streak.current)}</span><span className="text-[13px] text-slate">current streak</span></span>
          </span>
          <span className="flex flex-col text-sm">
            <span className="flex justify-between border-t border-slate-100 py-2"><span className="text-slate">Best streak</span><strong>{days(d.streak.best)}</strong></span>
            <span className="flex justify-between border-t border-slate-100 py-2"><span className="text-slate">Days studied</span><strong>{d.streak.studied} of {d.streak.days}</strong></span>
          </span>
        </Link>
        <div className="flex min-w-0 flex-[1_1_320px] flex-col gap-2.5">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <h2 className="text-lg font-bold">Last 7 weeks</h2>
            <span className="text-[13px] text-slate">Minutes studied per day</span>
          </div>
          <div className="grid grid-cols-[46px_repeat(7,minmax(0,30px))] gap-[5px] text-center text-[11px] text-slate-400" aria-hidden="true">
            <span />{["M", "T", "W", "T", "F", "S", "S"].map((x, i) => <span key={i}>{x}</span>)}
          </div>
          {d.weeks.map((w) => (
            <div key={w.label} className="grid grid-cols-[46px_repeat(7,minmax(0,30px))] items-center gap-[5px]">
              <span className="text-[11px] text-slate-400">{fmtDate(w.label, { month: "short", day: "numeric" })}</span>
              {w.days.map((x) => (
                <span key={x.date} title={x.minutes === null ? "" : `${fmtDate(x.date, { month: "short", day: "numeric" })}: ${x.minutes} min`}
                  className={`aspect-square rounded-[5px] ${heat(x.minutes)} ${x.today ? "outline-2 outline-offset-1 outline-streak" : ""}`} />
              ))}
            </div>
          ))}
          <div className="mt-0.5 flex items-center justify-end gap-1.5 text-[11px] text-slate">
            Less<span className="size-3 rounded-[3px] bg-slate-100" /><span className="size-3 rounded-[3px] bg-[#bfd6fd]" /><span className="size-3 rounded-[3px] bg-blue" /><span className="size-3 rounded-[3px] bg-navy" />More
          </div>
        </div>
      </section>

      <section className="flex flex-col gap-[18px] rounded-[20px] border border-line bg-white p-[22px]">
        <div className="flex flex-wrap items-baseline justify-between gap-3">
          <h2 className="text-lg font-bold">By unit</h2>
          <span className="text-[13px] text-slate">Accuracy on medium and hard questions</span>
        </div>
        {d.sections.every((g) => g.rows.every((r) => r.pct === null)) ? (
          <p className="text-sm leading-normal text-slate">Nothing to show yet. Answer 3 medium or hard questions in a unit and its accuracy appears here.</p>
        ) : (
          <>
            {d.sections.map((g) => {
              const rated = g.rows.filter((r) => r.pct !== null);
              const waiting = g.rows.length - rated.length;
              return (
                <div key={g.name} className="flex flex-col gap-3">
                  <span className="text-xs font-bold uppercase tracking-[0.07em] text-slate-400">{g.name}</span>
                  {rated.map((r) => (
                    <div key={r.slug} className="grid grid-cols-[minmax(0,1fr)_minmax(80px,2fr)_44px] items-center gap-3.5 text-sm">
                      <span className="min-w-0">{r.name}</span>
                      <span className="h-2.5 overflow-hidden rounded-full bg-slate-100"><span className={`block h-full rounded-full ${color(r.pct!)}`} style={{ width: `${r.pct}%` }} /></span>
                      <span className="text-right font-bold tabular-nums" title={`${r.answered} answered`}>{r.pct}%</span>
                    </div>
                  ))}
                  {waiting > 0 && (
                    <p className="text-sm leading-normal text-slate">
                      {rated.length === 0 ? "No units rated yet." : `${waiting} more unit${waiting === 1 ? "" : "s"} to go.`} A unit shows up after 3 medium or hard answers in it.
                    </p>
                  )}
                </div>
              );
            })}
            <div className="flex flex-wrap gap-4 border-t border-slate-100 pt-3.5 text-xs text-slate">
              <span className="flex items-center gap-1.5"><span className="size-2.5 rounded-[3px] bg-navy" />Strong · 75%+</span>
              <span className="flex items-center gap-1.5"><span className="size-2.5 rounded-[3px] bg-blue" />Getting there</span>
              <span className="flex items-center gap-1.5"><span className="size-2.5 rounded-[3px] bg-streak" />Focus here · under 60%</span>
            </div>
          </>
        )}
      </section>

      {d.tests.length > 0 && (
        <section className="rounded-[20px] border border-line bg-white p-2">
          <h2 className="px-3.5 pb-1.5 pt-3 text-lg font-bold">Tests taken</h2>
          {d.tests.map((t) => (
            <Link key={t.id} to={`/app/results/${t.id}`} className="flex items-center gap-3.5 rounded-[14px] px-3.5 py-3 text-navy hover:bg-canvas">
              <span className="flex min-w-0 flex-1 flex-col gap-0.5"><span className="text-[15px] font-semibold">{t.name}</span><span className="text-[13px] text-slate">{fmtDate(t.date, { month: "short", day: "numeric" })}</span></span>
              <span className="font-display text-base font-extrabold tabular-nums">{d.exam === "act" && t.score != null ? t.score : `${t.low}–${t.high}`}</span>
              <span className={`w-16 text-right text-[13px] font-bold ${t.delta === null ? "text-slate-400" : t.delta >= 0 ? "text-green-600" : "text-red-600"}`}>
                {t.delta === null ? "Start" : `${t.delta >= 0 ? "+" : ""}${t.delta}`}
              </span>
            </Link>
          ))}
        </section>
      )}
    </>
  );
}

function ScoreTrack({ d }: { d: ProgressData }) {
  const s = d.score!;
  const [lo, hi] = s.scale;
  const pos = (v: number) => Math.max(2, Math.min(98, ((v - lo) / (hi - lo)) * 100));
  const delta = s.now - s.start;
  return (
    <section className="flex flex-col gap-7 rounded-3xl bg-navy bg-[radial-gradient(rgba(147,197,253,0.14)_1.5px,transparent_1.5px)] bg-size-[22px_22px] p-[clamp(22px,3.4vw,34px)] text-white">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div className="flex flex-col gap-1.5">
          <span className="text-xs font-bold tracking-[0.08em] text-[#93c5fd]">{d.exam === "act" ? "YOUR APTORA SCORE" : "PRACTICE SCORE RANGE"}</span>
          <span className="font-display text-[clamp(44px,6vw,64px)] font-extrabold leading-none tracking-[-0.03em] tabular-nums">{d.exam === "act" ? (s.score ?? s.now) : `${s.low}–${s.high}`}</span>
          <span className="text-[13px] text-slate-300">From your {d.exam_label} diagnostic{s.count > 1 ? "s" : ""}, latest {fmtDate(d.tests[0]?.date ?? s.start_date, { month: "short", day: "numeric" })}</span>
        </div>
        {s.count > 1 && (
          <div className="flex flex-col gap-1 text-right">
            <span className={`font-display text-[22px] font-extrabold ${delta >= 0 ? "text-green-400" : "text-red-300"}`}>{delta >= 0 ? "+" : ""}{delta}</span>
            <span className="text-[13px] text-slate-300">since your {fmtDate(s.start_date, { month: "short", day: "numeric" })} diagnostic</span>
          </div>
        )}
      </div>
      <div className="relative pt-[92px]" aria-hidden="true">
        <div className="absolute top-0 size-[84px] -translate-x-1/2" style={{ left: `${pos(s.now)}%` }}><Ace skin="student" mood="proud" intro="cheer" name="prog" className="size-full" /></div>
        <div className="relative h-3 rounded-full bg-white/12">
          {s.count > 1 && <div className="absolute inset-y-0 rounded-full bg-blue" style={{ left: `${Math.min(pos(s.start), pos(s.now))}%`, width: `${Math.abs(pos(s.now) - pos(s.start))}%` }} />}
          {s.goal && s.goal > s.now && <div className="absolute top-[5px] h-0.5 bg-[repeating-linear-gradient(90deg,#93c5fd_0_6px,transparent_6px_12px)]" style={{ left: `${pos(s.now)}%`, width: `${pos(s.goal) - pos(s.now)}%` }} />}
          {s.count > 1 && <span className="absolute top-1/2 -ml-[7px] -mt-[7px] size-3.5 rounded-full border-[3px] border-[#93c5fd] bg-navy" style={{ left: `${pos(s.start)}%` }} />}
          <span className="absolute top-1/2 -ml-[11px] -mt-[11px] size-[22px] rounded-full border-4 border-blue bg-white" style={{ left: `${pos(s.now)}%` }} />
          {s.goal && <span className="absolute top-1/2 -ml-[15px] -mt-[15px] grid size-[30px] place-items-center rounded-full bg-streak text-white" style={{ left: `${pos(s.goal)}%` }}><Flag className="size-[15px]" strokeWidth={2.6} /></span>}
        </div>
        <div className="relative mt-3.5 h-10 text-xs">
          {s.count > 1 && <span className="absolute -translate-x-1/2 whitespace-nowrap text-center text-[#93c5fd]" style={{ left: `${pos(s.start)}%` }}>First<br />{s.start}</span>}
          <span className="absolute -translate-x-1/2 whitespace-nowrap text-center font-bold" style={{ left: `${pos(s.now)}%` }}>Now<br />{s.now}</span>
          {s.goal && <span className="absolute -translate-x-1/2 whitespace-nowrap text-center font-bold text-amber-300" style={{ left: `${pos(s.goal)}%` }}>Goal<br />{s.goal}</span>}
        </div>
      </div>
      <p className="text-[15px] leading-normal text-slate-300">
        {s.goal ? (s.goal > s.now ? `About ${s.goal - s.now} points to your goal` : "Your score is at or above your goal") : "Add a target score to track it here"}
        {s.days_left !== null ? `, with ${days(s.days_left)} until test day.` : "."} {d.exam === "act" ? "This is an estimate from a short diagnostic, not an official ACT score." : "The range is an estimate from a short diagnostic; it narrows as you take more tests."}
      </p>
    </section>
  );
}

// ============================================================================================
// Goals and achievements
// ============================================================================================

export function GoalsPage() {
  const { pathname } = useLocation();
  const navigate = useNavigate();
  const ach = pathname.startsWith(paths.achievements);
  useTitle(ach ? "Achievements" : "Goals and streaks");
  return (
    <AppShell role="student">
      <div className="flex flex-col gap-5">
        <SectionTabs group="progress" />
        <div className="flex flex-wrap items-end justify-between gap-3">
          <h1 className="text-[34px] font-extrabold tracking-[-0.025em]">{ach ? "Achievements" : "Goals and streaks"}</h1>
          <div role="tablist" className="flex gap-1 border-b border-line">
            {[[paths.goals, "Goals and streaks"], [paths.achievements, "Achievements"]].map(([to, l]) => (
              <button key={to} type="button" role="tab" aria-selected={pathname.startsWith(to)} onClick={() => navigate(to)}
                className={`cursor-pointer px-3.5 py-2.5 text-sm font-semibold ${pathname.startsWith(to) ? "text-navy shadow-[inset_0_-2px_0_#2563eb]" : "text-slate"}`}>{l}</button>
            ))}
          </div>
        </div>
        {ach ? <AchievementsBody /> : <GoalsBody />}
      </div>
    </AppShell>
  );
}

function GoalsBody() {
  const { data, error, reload } = useLoad("goals", progressApi.goals);
  const [modal, setModal] = useState(false);
  const [pick, setPick] = useState<number | null>(null);
  const [saving, setSaving] = useState(false);
  const [personal, setPersonal] = useState<Goals["personal"] | null>(null);
  const [draft, setDraft] = useState("");
  if (error) return <ErrorState title="Couldn't load your goals" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  const g: Goals = data;
  const list = personal ?? g.personal;
  const pct = Math.min(100, Math.round((100 * g.today_minutes) / g.goal_minutes));
  const left = Math.max(0, g.goal_minutes - g.today_minutes);
  const saveGoal = async () => {
    if (!pick) return setModal(false);
    setSaving(true);
    await learning.saveProfile({ daily_minutes: pick }).catch(() => {});
    await loadSummary(true);
    setSaving(false);
    setModal(false);
    reload();
  };
  const add = async (e: FormEvent) => {
    e.preventDefault();
    const t = draft.trim();
    if (!t) return;
    setDraft("");
    try {
      const created = await progressApi.addGoal(t);
      setPersonal([...list, created]);
    } catch {
      setDraft(t);
    }
  };
  const toggle = (id: number, done: boolean) => {
    setPersonal(list.map((p) => (p.id === id ? { ...p, done } : p)));
    void progressApi.setGoal(id, { done });
  };
  const remove = (id: number) => {
    setPersonal(list.filter((p) => p.id !== id));
    void progressApi.setGoal(id, { delete: true });
  };
  const t = g.milestones.test;
  return (
    <>
      <section className="flex flex-wrap items-stretch gap-4">
        <div className="flex flex-[1_1_280px] items-center gap-5 rounded-[18px] border border-line bg-white p-[22px]">
          <div className="grid size-[120px] shrink-0 place-items-center rounded-full" style={{ background: `conic-gradient(#2563eb 0 ${pct}%, #e2e8f0 ${pct}% 100%)` }}
            role="progressbar" aria-label="Today's study goal" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100}>
            <div className="flex size-24 flex-col items-center justify-center rounded-full bg-white">
              <span className="font-display text-[28px] font-extrabold leading-none">{g.today_minutes}</span>
              <span className="text-xs text-slate">of {g.goal_minutes} min</span>
            </div>
          </div>
          <div className="flex flex-col gap-1.5">
            <span className="text-[13px] text-slate">Daily goal</span>
            <span className="font-display text-xl font-bold leading-[1.25]">{left ? `${left} minutes to go` : "Done for today"}</span>
            <span className="text-[13px] text-slate-600">{left ? "Lessons, practice and flashcards all count." : "Nice work. Your streak is safe."}</span>
            <button type="button" onClick={() => (setPick(g.goal_minutes), setModal(true))} className="mt-1 cursor-pointer self-start rounded-[9px] border border-line bg-white px-2.5 py-1.5 text-xs font-semibold">Change goal</button>
          </div>
        </div>
        <div className="flex flex-[1.4_1_380px] flex-col gap-3.5 rounded-[18px] border border-[#fde7c2] bg-[#fffaf0] p-[22px]">
          <div className="flex items-center gap-3">
            <Flame className="size-9 text-[#ea8a0c]" aria-hidden="true" />
            <div>
              <p className="font-display text-[30px] font-extrabold leading-none">{g.streak}-day streak</p>
              <p className="mt-1 text-[13px] text-amber-900">Longest: {days(g.best)}{g.streak < g.best ? ` · ${g.best - g.streak} more to match it` : ""}</p>
            </div>
          </div>
          <div className="grid grid-cols-[repeat(14,1fr)] gap-1">
            {g.days.map((x) => (
              <span key={x.date} className="flex flex-col items-center gap-1 text-[10px] text-amber-900" title={fmtDate(x.date, { month: "short", day: "numeric" })}>
                <span className={`grid aspect-square w-full place-items-center rounded-md text-white ${x.met ? "bg-streak" : x.today ? "border-2 border-streak bg-[#fde7c2]" : "border border-[#fde7c2] bg-white"}`}>
                  {x.met && <Check className="size-3" strokeWidth={3} aria-label="Goal met" />}
                </span>
                {x.label}
              </span>
            ))}
          </div>
        </div>
      </section>
      <div className="flex flex-wrap items-start gap-4">
        <section className="flex min-w-0 flex-[1_1_380px] flex-col gap-3 rounded-2xl border border-line bg-white p-5">
          <div className="flex justify-between"><h2 className="text-lg font-extrabold">This week</h2><span className="text-[13px] text-slate">Resets Monday</span></div>
          {g.weekly.map((w) => {
            const v = Math.min(100, Math.round((100 * w.value) / Math.max(1, w.target)));
            const fmt = (n: number) => (w.unit === "min" ? (n >= 60 ? `${Math.floor(n / 60)}h ${String(n % 60).padStart(2, "0")}m` : `${n}m`) : String(n));
            return (
              <div key={w.key} className="flex flex-col gap-1.5 border-b border-slate-100 py-2.5">
                <span className="flex justify-between text-sm"><span className="font-semibold">{w.label}</span><span className="tabular-nums text-slate">{fmt(w.value)} / {fmt(w.target)}</span></span>
                <span className="h-1.5 rounded bg-slate-100"><span className={`block h-full rounded ${v >= 100 ? "bg-green-600" : "bg-blue"}`} style={{ width: `${v}%` }} /></span>
              </div>
            );
          })}
        </section>
        <section className="flex min-w-0 flex-[1_1_380px] flex-col gap-3 rounded-2xl border border-line bg-white p-5">
          <h2 className="text-lg font-extrabold">Milestones to test day</h2>
          <ol className="flex flex-col">
            {g.milestones.steps.map((m) => (
              <li key={m.title} className="flex gap-3 pb-3.5">
                {m.done ? <span className="grid size-[22px] shrink-0 place-items-center rounded-full bg-green-600 text-white"><Check className="size-[13px]" strokeWidth={3} aria-label="Done" /></span>
                  : <span className={`size-[22px] shrink-0 rounded-full bg-white ${m.next ? "border-[2.5px] border-blue-deep" : "border-2 border-slate-300"}`} />}
                <span className="text-sm"><strong>{m.title}</strong>
                  <span className={`block text-xs ${m.next ? "font-semibold text-blue-deep" : "text-slate"}`}>
                    {m.done ? (m.date ? `${fmtDate(m.date, { month: "short", day: "numeric" })} · done` : "Done") : m.next ? `Next up${m.progress ? ` · ${m.progress}` : ""}` : m.progress ?? ""}
                  </span>
                </span>
              </li>
            ))}
            <li className="flex gap-3">
              <span className="grid size-[22px] shrink-0 place-items-center rounded-full bg-navy text-white"><Flag className="size-3" aria-hidden="true" /></span>
              {t ? <span className="text-sm"><strong>{t.title}</strong><span className="block text-xs text-slate">{fmtDate(t.date)} · {days(t.days)}</span></span>
                : <span className="text-sm"><strong>Test day</strong><Link to={`${paths.onboarding}?step=2`} className="block text-xs font-semibold">Add your test date</Link></span>}
            </li>
          </ol>
        </section>
        <section className="flex min-w-0 flex-[1_1_300px] flex-col gap-2.5 rounded-2xl border border-line bg-white p-5">
          <h2 className="text-lg font-extrabold">Personal goals</h2>
          {list.length === 0 && <p className="text-sm text-slate">Add your own goals. Only you see them.</p>}
          {list.map((p) => (
            <div key={p.id} className="group flex items-center gap-2.5 py-1.5 text-sm">
              <input id={`pg-${p.id}`} type="checkbox" checked={p.done} onChange={(e) => toggle(p.id, e.target.checked)} className="size-[18px] accent-blue-deep" />
              <label htmlFor={`pg-${p.id}`} className={`flex-1 ${p.done ? "text-slate-400 line-through" : ""}`}>{p.text}</label>
              <button type="button" onClick={() => remove(p.id)} aria-label={`Remove "${p.text}"`} className="cursor-pointer text-slate-300 opacity-0 hover:text-red-600 focus:opacity-100 group-hover:opacity-100"><Trash2 className="size-4" aria-hidden="true" /></button>
            </div>
          ))}
          <form onSubmit={add} className="mt-1 flex gap-1.5">
            <input value={draft} onChange={(e) => setDraft(e.target.value)} maxLength={140} placeholder="Add a goal" aria-label="New goal" className="input h-10 min-w-0 flex-1 rounded-[10px] text-sm" />
            <button type="submit" className="btn btn-dark btn-sm h-10">Add</button>
          </form>
        </section>
      </div>
      <Dialog open={modal} title="Daily goal" onClose={() => setModal(false)}
        actions={<>
          <button type="button" onClick={() => setModal(false)} className="btn btn-secondary btn-sm">Cancel</button>
          <button type="button" onClick={saveGoal} disabled={saving} aria-busy={saving} className="btn btn-primary btn-sm">Save</button>
        </>}>
        <div className="mb-3 grid grid-cols-4 gap-2" role="radiogroup" aria-label="Minutes per day">
          {[15, 30, 45, 60].map((v) => (
            <button key={v} type="button" role="radio" aria-checked={pick === v} onClick={() => setPick(v)}
              className={`cursor-pointer rounded-xl border-[1.5px] px-1 py-3 font-display font-bold text-navy ${pick === v ? "border-blue-deep bg-sky" : "border-line bg-white"}`}>{v} min</button>
          ))}
        </div>
        Changing your goal won't break your streak, but days only count when they meet the goal in place that day.
      </Dialog>
    </>
  );
}

const SHAPES = [
  { clip: "polygon(50% 0,93% 25%,93% 75%,50% 100%,7% 75%,7% 25%)", rim: "#1b46a8", ring: "#93c5fd", face: "#2563eb", shadow: "#12327a", bar: "bg-blue-deep" },
  { clip: "circle(50% at 50% 50%)", rim: "#c2620a", ring: "#fde68a", face: "#f59e0b", shadow: "#8f4706", bar: "bg-streak" },
  { clip: "polygon(50% 0,100% 13%,100% 50%,82% 80%,50% 100%,18% 80%,0 50%,0 13%)", rim: "#15803d", ring: "#86efac", face: "#22a559", shadow: "#0f5c2c", bar: "bg-green-600" },
  { clip: "polygon(30% 0,70% 0,100% 30%,100% 70%,70% 100%,30% 100%,0 70%,0 30%)", rim: "#0a1226", ring: "#93c5fd", face: "#101c38", shadow: "#000000", bar: "bg-navy" },
];
const LOCKED = { rim: "#cbd5e1", ring: "#f8fafc", face: "#e2e8f0", shadow: "#b8c2d0" };
const BADGE_ICONS: Record<string, typeof Flag> = {
  award: Award, footprints: Footprints, layers: Layers, flame: Flame, zap: Zap, "book-open": BookOpen, trophy: Trophy,
  "gamepad-2": Gamepad2, "clipboard-check": ClipboardCheck, "rotate-ccw": RotateCcw, "trending-up": TrendingUp, target: Target,
};

/** With nothing earned yet: name the badge the student is closest to, from the real counts, or how badges are earned. */
export function firstBadgeHint(a: Achievements): string {
  const open = a.groups.flatMap((g) => g.items).filter((it) => !it.earned && it.current > 0 && it.total > 0);
  const near = open.sort((x, y) => y.current / y.total - x.current / x.total)[0];
  return near ? `Closest: ${near.name}, ${near.current} of ${near.total}. ${near.desc}.`
    : "The quickest ones: reach Familiar on a skill, take a diagnostic or study 3 days in a row.";
}

function AchievementsBody() {
  const { data, error, reload } = useLoad("achievements", progressApi.achievements);
  if (error) return <ErrorState title="Couldn't load achievements" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  const a: Achievements = data;
  return (
    <>
      <section className="flex flex-wrap items-center gap-4 rounded-[18px] bg-navy p-[22px] text-white">
        <Ace skin="student" mood={a.latest ? "proud" : "encouraging"} intro={a.latest ? "celebrate" : "wave"} className="size-[72px] shrink-0" />
        <div className="flex-[1_1_260px]">
          {a.latest ? (
            <>
              <p className="text-xs font-semibold text-[#93c5fd]">Latest · earned {fmtDate(a.latest.earned, { month: "short", day: "numeric" })}</p>
              <p className="mt-1 font-display text-2xl font-extrabold">{a.latest.name}: {a.latest.desc.charAt(0).toLowerCase() + a.latest.desc.slice(1)}</p>
            </>
          ) : (
            <>
              <p className="font-display text-2xl font-extrabold">No badges yet.</p>
              <p className="mt-1 text-sm leading-normal text-[#93c5fd]">{firstBadgeHint(a)}</p>
            </>
          )}
        </div>
        <div className="flex gap-5">
          <div><p className="font-display text-[28px] font-extrabold">{a.earned}</p><p className="text-xs text-[#93c5fd]">earned</p></div>
          <div><p className="font-display text-[28px] font-extrabold">{a.total - a.earned}</p><p className="text-xs text-[#93c5fd]">to go</p></div>
        </div>
      </section>
      {a.groups.map((g, gi) => {
        const sh = SHAPES[gi % SHAPES.length];
        return (
          <section key={g.name} className="flex flex-col gap-3" aria-labelledby={`ach-${gi}`}>
            <h2 id={`ach-${gi}`} className="text-lg font-extrabold">{g.name}</h2>
            <div className="grid grid-cols-[repeat(auto-fill,minmax(180px,1fr))] gap-3">
              {g.items.map((it) => {
                const e = !!it.earned;
                const k = e ? sh : LOCKED;
                const Icon = BADGE_ICONS[it.icon] ?? Flag;
                const bar = !e && it.total > 1;
                return (
                  <div key={it.key} className="flex flex-col items-center gap-2 rounded-[20px] border border-line bg-white px-4 pb-4 pt-5 text-center">
                    <span className="relative mb-1.5 block h-[82px] w-[78px]" aria-hidden="true">
                      <span className="absolute left-0 top-1 size-[78px]" style={{ clipPath: sh.clip, background: k.shadow }} />
                      <span className="absolute left-0 top-0 size-[78px]" style={{ clipPath: sh.clip, background: k.rim }} />
                      <span className="absolute left-1.5 top-1.5 size-[66px]" style={{ clipPath: sh.clip, background: k.ring }} />
                      <span className="absolute left-[9px] top-[9px] size-[60px]" style={{ clipPath: sh.clip, background: k.face }} />
                      <span className="absolute left-5 top-4 h-[9px] w-4 -rotate-30 rounded-full" style={{ background: `rgba(255,255,255,${e ? 0.35 : 0.7})` }} />
                      <span className={`absolute inset-0 grid size-[78px] place-items-center ${e ? "text-white" : "text-slate-400"}`}><Icon className="size-[30px]" strokeWidth={2.4} /></span>
                      {!e && <span className="absolute -right-0.5 bottom-0 grid size-[26px] place-items-center rounded-full border-2 border-line bg-white text-slate-400"><Lock className="size-3" strokeWidth={2.6} /></span>}
                    </span>
                    <span className="font-display text-base font-extrabold">{it.name}</span>
                    <span className="text-xs leading-snug text-slate">{it.desc}</span>
                    {bar && <span className="mt-0.5 h-1.5 w-full overflow-hidden rounded-full bg-slate-100"><span className={`block h-full rounded-full ${sh.bar}`} style={{ width: `${(100 * it.current) / it.total}%` }} /></span>}
                    <span className={`text-xs font-bold ${e ? "text-green-600" : "text-slate"}`}>
                      {e ? `Earned ${fmtDate(it.earned!, { month: "short", day: "numeric" })}` : it.total > 1 ? `${it.current} of ${it.total}` : "Not yet"}
                    </span>
                  </div>
                );
              })}
            </div>
          </section>
        );
      })}
    </>
  );
}
