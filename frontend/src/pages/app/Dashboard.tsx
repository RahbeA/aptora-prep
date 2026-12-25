import { ArrowRight, Check, ChevronRight, Circle, Flame, Map, Play, Rocket, Snowflake, Zap, type LucideIcon } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router";
import { Ace, type AceAction, type AceMood } from "../../components/Ace";
import { AppShell } from "../../components/app/AppShell";
import { ProgressBar } from "../../components/ds/meters";
import { CardSkeleton, ErrorState } from "../../components/ds/feedback";
import { PickLink } from "../../components/app/PickLink";
import { useAuth } from "../../lib/auth";
import { knowledgeApi, PICK_CTA, pickHeading, type KnowledgePlan, type NextUp, type Pick } from "../../lib/knowledge";
import { afterHero, pickCta } from "../../lib/homePlan";
import { fmtDate, learning, monthCountdown, useSummary, type PlanItem, type Summary, type TestPreset } from "../../lib/learning";
import { paths } from "../../routes";

export default function Dashboard() {
  return (
    <AppShell role="student">
      <DashboardBody />
    </AppShell>
  );
}

function greeting() {
  const h = new Date().getHours();
  return h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening";
}

function dxMeta(dx: Extract<Summary["diagnostic"], { status: "in_progress" }>) {
  if (!dx.total) return "Your answers and time are saved.";
  const left = dx.time_left != null ? ` · ${Math.max(1, Math.round(dx.time_left / 60))} min left` : "";
  const done = dx.unit === "sections" ? `${dx.done ?? 0} of ${dx.total} sections done` : `${dx.done ?? 0} of ${dx.total} answered`;
  return `${done}${left}. Your answers are saved.`;
}

/** The live knowledge model's next-up pick and plan v1 (docs/knowledge-model.md sections 8 and 9). Either can
 *  fail or be off; the hub then falls back to the summary's rule-based plan. */
function useKnowledgeHub() {
  const [k, setK] = useState<{ next: NextUp | null; plan: KnowledgePlan | null; loaded: boolean }>({ next: null, plan: null, loaded: false });
  useEffect(() => {
    let live = true;
    Promise.allSettled([knowledgeApi.nextUp(), knowledgeApi.plan()]).then(([n, p]) => {
      if (live) setK({ next: n.status === "fulfilled" ? n.value : null, plan: p.status === "fulfilled" ? p.value : null, loaded: true });
    });
    return () => { live = false; };
  }, []);
  return k;
}

type Row = { title: string; meta: string; to: string; pick?: Pick };

/** A plan row for a pick. `said` is the reason the hero card already shows: a row never repeats it. */
const pickRow = (p: Pick, said?: string): Row => ({ title: p.title, meta: [p.minutes ? `${p.minutes} min` : "", p.reason !== said ? p.reason : ""].filter(Boolean).join(" · "), to: p.to, pick: p });

/** Where "Start diagnostic" goes for a student who already finished setup: straight to the test, not back
 *  through onboarding. Only a Both / Not sure student who hasn't leaned ACT still picks a test first (step 4). */
export function dxStart(s: { exam: Summary["exam"]; exam_label: string; lead_exam?: string }): { to: string } | { start: "sat" } {
  if (s.exam_label === "ACT") return { to: paths.actDiagnostic };
  if (s.exam === "sat" || s.lead_exam === "sat") return { start: "sat" };  // already chose SAT first: no second ask
  return { to: `${paths.onboarding}?step=4` };
}

const CTA = "btn btn-primary min-h-[52px] rounded-[14px] px-6 text-[17px] font-bold shadow-[0_4px_0_#1b46a8]";

/** Starts the SAT diagnostic and opens it. */
function StartSatDx({ label }: { label: string }) {
  const nav = useNavigate();
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState(false);
  const go = () => {
    setBusy(true);
    setFailed(false);
    learning.startDiagnostic("sat").then(({ id }) => nav(`${paths.assessments}/${id}`), () => { setBusy(false); setFailed(true); });
  };
  return (
    <>
      <button type="button" onClick={go} disabled={busy} aria-busy={busy} className={CTA} data-testid="start-sat-dx">
        {busy ? "Starting…" : label}
        <ArrowRight className="size-[18px]" aria-hidden="true" />
      </button>
      {failed && <span role="alert" className="text-sm text-white">We couldn't start the diagnostic. Please try again.</span>}
    </>
  );
}

function DashboardBody() {
  const { user } = useAuth();
  const { data, status, reload } = useSummary();
  const k = useKnowledgeHub();
  if (!data) return status === "error" ? <ErrorState title="Couldn't load your dashboard" onRetry={reload} /> : <CardSkeleton />;
  const s = data;
  if (s.diagnostic.status === "submitted" && !k.loaded) return <CardSkeleton />;
  const today = new Date().toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" });

  // What to do next: the recommender's pick once the diagnostic is in, else the diagnostic itself.
  const dx = s.diagnostic;
  const pick = dx.status === "submitted" ? k.next?.pick ?? null : null;
  const start = dxStart(s);
  const next: { label: string; title: string; meta: string; to: string; cta: string; why?: string } =
    pick
      ? { label: `Up next · ${s.exam_label}`, title: pickHeading(pick), meta: pick.minutes ? `About ${pick.minutes} min` : "", why: pick.reason, to: pick.to, cta: pickCta(pick, PICK_CTA[pick.kind]) }
      : dx.status === "none"
      ? { label: "Start here", title: `Take your ${s.exam_label} diagnostic`, meta: "Find out where you stand so your plan starts in the right place.", to: "to" in start ? start.to : "", cta: "Start diagnostic" }
      : dx.status === "in_progress"
        ? { label: "Up next", title: `Finish your ${s.exam_label} diagnostic`, meta: dxMeta(dx), to: dx.exam === "act" ? paths.actDiagnostic : `${paths.assessments}/${dx.id}`, cta: "Continue diagnostic" }
        : s.plan[0]
          ? { label: `Up next · ${s.exam_label}`, title: s.plan[0].title.replace(/^(Lesson|Practice): /, ""), meta: s.plan[0].meta, to: s.plan[0].to, cta: s.plan[0].kind === "lesson" ? "Start lesson" : s.plan[0].kind === "practice" ? "Start practice" : "Review" }
          : { label: "Up next", title: "Explore your course", meta: "You aced the diagnostic. Start with new material.", to: paths.courses, cta: "Open your path" };
  // Before the diagnostic is in, the hero is the whole plan, so the plan list is hidden (it would repeat the hero).
  // Today's plan: plan v1 when it's on and has items; once today's goal is met it's empty on purpose. Otherwise
  // the older rule-based plan from the summary, then the next-up pick, then the course page: never an empty list.
  const v1 = k.plan?.enabled ? k.plan : null;
  const goalDone = dx.status === "submitted" && !!v1?.goal_met && !v1.items.length;
  const source: "v1" | "legacy" | "next" | "course" | "diagnostic" =
    dx.status !== "submitted" ? "diagnostic" : v1?.items.length ? "v1" : goalDone ? "v1" : s.plan.length ? "legacy" : pick ? "next" : "course";
  const fullPlan: Row[] =
    source === "diagnostic" ? []
      : source === "v1" ? v1!.items.map((p) => pickRow(p, next.why))
        : source === "legacy" ? s.plan.map((p: PlanItem) => ({ title: p.title, meta: p.meta, to: p.to }))
          : source === "next" ? [pickRow(pick!, next.why)]
            : [{ title: "Explore your course", meta: "See every lesson that's ready now", to: paths.courses }];
  // The hero already shows the plan's first item, so the list starts at the second one ("After that").
  const { rows: plan, led } = afterHero(fullPlan, next);
  // Today's minutes live in one place, the Daily goal card. The hero's bar only shows diagnostic progress.
  const dxPct = dx.status === "in_progress" && dx.total ? Math.min(100, Math.round(((dx.done ?? 0) / dx.total) * 100)) : null;
  const met = goalMet(s.today_minutes, s.goal_minutes);
  const aceLine =
    dx.status !== "submitted" ? "Let’s find out where you are first." : met ? "Goal met. Nice work today." : s.today_minutes ? "Good start. Keep it going." : "Ready when you are.";

  return (
    <div className="mx-auto flex w-full max-w-[880px] flex-col gap-5">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div className="flex flex-col gap-1">
          <p className="text-sm text-slate">
            {today}
            {s.days_left !== null && ` · ${s.days_left} day${s.days_left === 1 ? "" : "s"} until your ${s.exam_label}`}
          </p>
          <h1 className="text-[clamp(28px,3.6vw,40px)] font-extrabold tracking-[-0.025em]">{greeting()}, {user?.first_name}</h1>
        </div>
        <StatChips s={s} />
      </div>

      <section className="sheet-dark flex flex-wrap items-center gap-6 rounded-3xl bg-navy p-[clamp(20px,3vw,32px)] text-white" aria-labelledby="next-title" data-testid={dx.status === "none" ? "take-dx-card" : "next-card"} data-next-up={pick ? pick.kind : undefined}>
        <div className="flex flex-none flex-col items-center gap-2.5">
          <div className="max-w-[190px] rounded-[14px] bg-white px-3.5 py-2.5 text-center text-sm leading-snug text-navy">{aceLine}</div>
          <Ace skin="student" mood={met ? "proud" : "encouraging"} intro="wave" name="dash" className="size-[130px] shrink-0" />
        </div>
        <div className="flex min-w-0 flex-[1_1_300px] flex-col gap-3.5">
          <p className="text-xs font-bold uppercase tracking-[0.08em] text-blue-300">{next.label}</p>
          <h2 id="next-title" className="text-[clamp(24px,2.8vw,32px)] font-extrabold leading-[1.1] tracking-[-0.02em]">{next.title}</h2>
          {next.meta && <p className="text-sm text-slate-300">{next.meta}</p>}
          {next.why && <p className="text-[15px] leading-snug text-white" data-testid="next-up-reason"><span className="font-semibold text-blue-300">Why this: </span>{next.why}</p>}
          {dxPct !== null && (
            <div className="h-2 overflow-hidden rounded-full bg-white/14" role="progressbar" aria-label="Diagnostic progress" aria-valuenow={dxPct} aria-valuemin={0} aria-valuemax={100}>
              <div className="h-full rounded-full bg-blue" style={{ width: `${dxPct}%` }} />
            </div>
          )}
          <div className="flex flex-wrap items-center gap-3">
            {pick ? (
              <PickLink pick={pick} testId="next-up-cta" className={CTA}>
                {next.cta}
                <ArrowRight className="size-[18px]" aria-hidden="true" />
              </PickLink>
            ) : dx.status === "none" && "start" in start ? (
              <StartSatDx label={next.cta} />
            ) : (
              <Link to={next.to} className={CTA}>
                {next.cta}
                <ArrowRight className="size-[18px]" aria-hidden="true" />
              </Link>
            )}
            {dx.status === "submitted" && (
              <>
                {dx.exam === "act" && dx.score != null && (
                  <span className="text-sm font-semibold text-white" data-testid="dash-score">Your Aptora score: {dx.score}</span>
                )}
                <Link to={`/app/results/${dx.id}`} className="inline-flex min-h-11 items-center text-sm font-semibold text-blue-300 underline" data-testid="open-results">View diagnostic results</Link>
              </>
            )}
          </div>
        </div>
      </section>

      {source !== "diagnostic" && (
      <section className="rounded-[20px] border border-line bg-white p-2" aria-labelledby="plan-title" data-testid="todays-plan" data-source={source}>
        <div className="flex items-center justify-between px-3.5 pb-1.5 pt-3">
          <h2 id="plan-title" className="text-lg font-bold">{led && plan.length ? "After that" : "Today's plan"}</h2>
          <span className="text-[13px] text-slate">
            {goalDone ? "Done for today" : source === "v1" && v1 ? `About ${v1.total_minutes} min today · ${fullPlan.length} step${fullPlan.length === 1 ? "" : "s"}` : `${fullPlan.length} step${fullPlan.length === 1 ? "" : "s"}`}
          </span>
        </div>
        {goalDone ? (
          <p className="px-3.5 pb-3.5 text-sm text-slate" data-testid="plan-goal-met">You met today's {v1!.daily_minutes}-minute goal. The pick above is optional if you want to keep going.</p>
        ) : !plan.length ? (
          <p className="px-3.5 pb-3.5 text-sm text-slate" data-testid="plan-one-step">The step above is today's whole plan.</p>
        ) : (
          <ol>
            {plan.map((p, i) => {
              const now = i === 0 && !led;
              const Icon = now ? Play : Circle;
              const cls = `flex items-center gap-3.5 rounded-[14px] px-3.5 py-3 text-navy hover:bg-slate-50 ${now ? "bg-[#f5f8ff]" : ""}`;
              const body = (
                <>
                  <span className={`grid size-8 shrink-0 place-items-center rounded-full border-2 ${now ? "border-blue-deep bg-blue-deep text-white" : "border-line bg-white text-slate-300"}`}>
                    <Icon className="size-4" strokeWidth={2.5} aria-hidden="true" />
                  </span>
                  <span className="flex min-w-0 flex-1 flex-col gap-px">
                    <span className="text-[15px] font-semibold">{p.title}</span>
                    <span className="text-[13px] text-slate">{p.meta}</span>
                  </span>
                  <ChevronRight className="size-[18px] shrink-0 text-slate-400" aria-hidden="true" />
                </>
              );
              return (
                <li key={`${i}-${p.title}`}>
                  {p.pick ? <PickLink pick={p.pick} className={cls} testId="plan-item">{body}</PickLink> : <Link to={p.to} className={cls} data-testid="plan-item">{body}</Link>}
                </li>
              );
            })}
          </ol>
        )}
      </section>
      )}

      <div className="grid grid-cols-[repeat(auto-fit,minmax(min(100%,300px),1fr))] gap-3.5">
        <Link to={paths.goals} className="flex items-center gap-4 rounded-[20px] border border-line bg-white p-5 text-navy hover:border-slate-300" data-testid="goal-ring-card">
          <GoalRing minutes={s.today_minutes} goal={s.goal_minutes} />
          <span className="flex flex-col gap-[3px]">
            <span className="text-sm font-medium text-slate">Daily goal</span>
            <span className="font-display text-[17px] font-bold leading-tight">
              {goalMet(s.today_minutes, s.goal_minutes) ? "Goal met today" : `${Math.max(1, s.goal_minutes) - s.today_minutes} min to go`}
            </span>
            <span className="text-[13px] text-slate">{s.today_minutes} of {s.goal_minutes} min today{s.streak ? ` · ${s.streak}-day streak` : ""}</span>
          </span>
        </Link>
        <Link to={paths.actillion} className="flex items-center gap-4 rounded-[20px] border border-line bg-white p-5 text-navy hover:border-slate-300" data-testid="actillion-card">
          <span className="grid size-[72px] shrink-0 place-items-center rounded-full bg-navy text-[#ffc53d]">
            <Rocket className="size-8" aria-hidden="true" />
          </span>
          <span className="flex flex-col gap-[3px]">
            <span className="text-sm font-medium text-slate">Daily game</span>
            <span className="font-display text-[17px] font-bold leading-tight">Play today's Actillion</span>
            <span className="text-[13px] text-slate">7 prompts, 25 seconds each. New puzzle every day.</span>
          </span>
        </Link>
        <Link to={paths.courses} className="flex flex-col gap-3 rounded-[20px] border border-line bg-white p-5 text-navy hover:border-slate-300">
          <span className="flex items-center justify-between">
            <span className="text-sm font-medium text-slate">{s.path.label}</span>
            <Map className="size-[18px] text-blue-deep" aria-hidden="true" />
          </span>
          <span className="flex items-baseline gap-2">
            <span className="font-display text-[32px] font-extrabold leading-none">{s.path.mastered_pct + s.path.learning_pct}%</span>
            <span className="text-[13px] text-slate">of {s.path.skills} skills started</span>
          </span>
          <ProgressBar mastered={s.path.mastered_pct} inProgress={s.path.learning_pct} label={s.path.label} />
          <span className="text-[13px] font-semibold text-blue-deep">Open your path</span>
        </Link>
        {s.test_date ? (
          <Link to={`${paths.onboarding}?step=2`} className="flex items-center gap-3.5 rounded-[20px] border border-line bg-white p-5 text-navy hover:border-slate-300">
            <span className="w-14 shrink-0 rounded-[14px] border border-line py-1.5 text-center">
              <span className="block text-[11px] font-bold tracking-[0.04em] text-red-600">{fmtDate(s.test_date, { month: "short" }).toUpperCase()}</span>
              <span className="font-display text-2xl font-extrabold leading-tight">{fmtDate(s.test_date, { day: "numeric" })}</span>
            </span>
            <span className="flex flex-col gap-[3px]">
              <span className="text-sm font-medium text-slate">Test day</span>
              <span className="font-display text-[17px] font-bold leading-tight">Your {s.exam_label}</span>
              <span className="text-[13px] text-slate">{fmtDate(s.test_date, { weekday: "long" })} · {s.days_left} days away{s.target_score ? ` · goal ${s.target_score}` : ""}</span>
            </span>
          </Link>
        ) : (
          <NoDateCard target={s.target_score} />
        )}
      </div>
    </div>
  );
}

/** Today's minutes against the daily goal, as a ring. */
/** The ring and the text both use this, so a goal of 0 can't read as met while the ring shows 0%. */
export const goalMet = (minutes: number, goal: number) => minutes >= Math.max(1, goal);

/** No exact test date: a month-level preset (Kentucky state ACT), or the prompt to add one. */
function NoDateCard({ target }: { target: number | null }) {
  const [preset, setPreset] = useState<TestPreset | null>(null);
  useEffect(() => {
    let live = true;
    learning.profile().then((r) => live && setPreset(r.profile.preset ?? null), () => {});
    return () => { live = false; };
  }, []);
  if (preset && !preset.date) {
    const [y, m] = preset.month.split("-").map(Number);
    const month = new Date(y, m - 1, 1);
    const away = monthCountdown(preset.month);
    return (
      <Link to={`${paths.onboarding}?step=2`} className="flex items-center gap-3.5 rounded-[20px] border border-line bg-white p-5 text-navy hover:border-slate-300" data-testid="preset-card">
        <span className="w-14 shrink-0 rounded-[14px] border border-line py-1.5 text-center">
          <span className="block text-[11px] font-bold tracking-[0.04em] text-red-600">{month.toLocaleDateString("en-US", { month: "short" }).toUpperCase()}</span>
          <span className="font-display text-lg font-extrabold leading-tight">{y}</span>
        </span>
        <span className="flex flex-col gap-[3px]">
          <span className="text-sm font-medium text-slate">Test day</span>
          <span className="font-display text-[17px] font-bold leading-tight">{preset.label}</span>
          {(away || target) && <span className="text-[13px] text-slate">{[away && away[0].toUpperCase() + away.slice(1), target && `goal ${target}`].filter(Boolean).join(" · ")}</span>}
        </span>
      </Link>
    );
  }
  return (
    <Link to={`${paths.onboarding}?step=2`} className="flex flex-col justify-center gap-1 rounded-[20px] border-[1.5px] border-dashed border-slate-400 bg-white p-5 text-navy hover:border-slate-500">
      <span className="font-display text-[17px] font-bold">Add your test date</span>
      <span className="text-[13px] text-slate">See a countdown to test day here.</span>
    </Link>
  );
}

export function GoalRing({ minutes, goal, size = 72 }: { minutes: number; goal: number; size?: number }) {
  const pct = Math.min(100, Math.round((minutes / Math.max(1, goal)) * 100));
  const r = 30;
  const c = 2 * Math.PI * r;
  const met = goalMet(minutes, goal);
  return (
    <span className="relative grid shrink-0 place-items-center" style={{ width: size, height: size }} role="img" aria-label={`${minutes} of ${goal} minutes today`}>
      <svg viewBox="0 0 72 72" className="absolute inset-0 size-full -rotate-90" aria-hidden="true">
        <circle cx="36" cy="36" r={r} fill="none" strokeWidth="8" className="stroke-[#eef4ff]" />
        <circle
          cx="36" cy="36" r={r} fill="none" strokeWidth="8" strokeLinecap="round"
          className={met ? "stroke-green-600" : "stroke-blue-deep"}
          strokeDasharray={c} strokeDashoffset={c * (1 - pct / 100)}
          style={{ transition: "stroke-dashoffset 600ms ease" }}
        />
      </svg>
      {met ? <Check className="size-6 text-green-600" strokeWidth={3} aria-hidden="true" /> : <span className="font-display text-sm font-extrabold tabular-nums" aria-hidden="true">{pct}%</span>}
    </span>
  );
}

// ---------- Stat chips with popovers ----------

type StatKey = "streak" | "xp";

function StatChips({ s }: { s: Summary }) {
  const [open, setOpen] = useState<StatKey | null>(null);
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => !ref.current?.contains(e.target as Node) && setOpen(null);
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(null);
    document.addEventListener("mousedown", onDown);
    document.addEventListener("keydown", onKey);
    return () => { document.removeEventListener("mousedown", onDown); document.removeEventListener("keydown", onKey); };
  }, [open]);

  // A goal of 0 counts as 1 minute, as in the backend's streak_info, so 0 of 0 isn't "met" and nothing divides by 0.
  const goal = Math.max(1, s.goal_minutes);
  const goalLeft = Math.max(0, goal - s.today_minutes);
  const xpPct = Math.round(((s.xp - s.level_floor) / (s.level_ceiling - s.level_floor)) * 100);
  const chips: { k: StatKey; Icon: LucideIcon; value: string; aria: string; ink: string; on: string }[] = [
    { k: "streak", Icon: Flame, value: String(s.streak), aria: `${s.streak}-day streak`, ink: "text-[#ea8a0c]", on: "border-[#fcd9a0] bg-[#fff7ea]" },
    { k: "xp", Icon: Zap, value: s.xp.toLocaleString(), aria: `${s.xp} XP`, ink: "text-blue-deep", on: "border-blue-300 bg-[#eef4ff]" },
  ];
  const panels: Record<StatKey, { kicker: string; kickInk: string; head: string; big: string; sub: string; mood: AceMood; intro: AceAction; bar?: [string, string, number, string]; rows: [string, string][]; to: string; cta: string }> = {
    streak: {
      kicker: "LEARNING STREAK", kickInk: "text-[#c2710c]", head: "bg-[#fff7ea]", big: `${s.streak} day${s.streak === 1 ? "" : "s"}`,
      sub: s.best_streak ? `Best ever: ${s.best_streak} day${s.best_streak === 1 ? "" : "s"}` : "Meet your daily goal to start one", mood: s.streak ? "proud" : "encouraging", intro: s.streak ? "cheer" : "nod",
      rows: [["Today", goalLeft ? `${goalLeft} min to go` : "Goal met"], ["Daily goal", `${s.goal_minutes} min`]], to: paths.goals, cta: "See goals and streaks",
    },
    xp: {
      kicker: `LEVEL ${s.level}`, kickInk: "text-blue-deep", head: "bg-[#eef4ff]", big: `${s.xp.toLocaleString()} XP`, sub: `${s.level_ceiling - s.xp} XP to level ${s.level + 1}`, mood: "excited", intro: "hop",
      bar: [`Level ${s.level + 1}`, `${s.xp.toLocaleString()} / ${s.level_ceiling.toLocaleString()}`, xpPct, "bg-blue-deep"],
      rows: [["Correct answer", "+2 XP"]], to: paths.progress, cta: "See progress",
    },
  };
  const p = open ? panels[open] : null;

  return (
    <div ref={ref} className="relative ml-auto flex gap-2">
      {chips.map((c) => (
        <button
          key={c.k}
          type="button"
          aria-label={c.aria}
          aria-expanded={open === c.k}
          aria-controls="stat-panel"
          onClick={() => setOpen(open === c.k ? null : c.k)}
          className={`inline-flex min-h-11 cursor-pointer items-center gap-[7px] rounded-full border-[1.5px] px-3.5 font-display text-base font-extrabold text-navy transition hover:border-slate-300 ${open === c.k ? c.on : "border-line bg-white"}`}
        >
          <c.Icon className={`size-[18px] ${c.ink}`} aria-hidden="true" />
          {c.value}
        </button>
      ))}
      {p && open && (
        <div id="stat-panel" role="dialog" aria-label={open} className="pop absolute right-0 top-[calc(100%+10px)] z-40 w-[min(340px,calc(100vw-32px))] overflow-hidden rounded-[20px] border border-line bg-white shadow-[0_28px_56px_-24px_rgba(16,28,56,0.4)]">
          <div className={`flex items-center gap-3.5 px-[18px] pb-4 pt-[18px] ${p.head}`}>
            <Ace skin="student" key={open} mood={p.mood} intro={p.intro} track={false} name="stat" className="size-16 shrink-0" />
            <div className="flex flex-col gap-0.5">
              <span className={`text-xs font-bold tracking-[0.07em] ${p.kickInk}`}>{p.kicker}</span>
              <span className="font-display text-[28px] font-extrabold leading-[1.05]">{p.big}</span>
              <span className="text-[13px] text-slate-600">{p.sub}</span>
            </div>
          </div>
          <div className="flex flex-col gap-3.5 px-[18px] pb-[18px] pt-4">
            {open === "streak" && (
              <div className="grid grid-cols-7 gap-1.5 text-center text-[11px] text-slate">
                {s.week.map((d) => (
                  <span key={d.date} className={`flex flex-col items-center gap-[5px] ${d.today ? "font-bold text-navy" : ""}`}>
                    <span className={`grid size-[30px] place-items-center rounded-full border-2 ${d.met ? "border-transparent bg-streak text-white" : d.today ? "border-streak bg-white text-streak" : "border-transparent bg-slate-100 text-slate-300"}`}>
                      {d.met ? <Check className="size-3.5" strokeWidth={3} aria-label="Goal met" /> : d.today ? <Flame className="size-3.5" aria-label="Today" /> : <Snowflake className="size-3.5 opacity-0" aria-label="Missed" />}
                    </span>
                    {d.day}
                  </span>
                ))}
              </div>
            )}
            {p.bar && (
              <div className="flex flex-col gap-1.5">
                <div className="flex justify-between text-[13px]"><span className="font-semibold">{p.bar[0]}</span><span className="tabular-nums text-slate">{p.bar[1]}</span></div>
                <div className="h-2.5 overflow-hidden rounded-full bg-[#eef4ff]"><div className={`h-full rounded-full ${p.bar[3]}`} style={{ width: `${p.bar[2]}%` }} /></div>
              </div>
            )}
            <div className="flex flex-col">
              {p.rows.map(([k, v]) => (
                <div key={k} className="flex justify-between gap-3 border-t border-slate-100 py-[9px] text-sm"><span className="text-slate-600">{k}</span><span className="font-bold tabular-nums">{v}</span></div>
              ))}
            </div>
            <Link to={p.to} className="btn btn-secondary min-h-11 w-full">{p.cta}</Link>
          </div>
        </div>
      )}
    </div>
  );
}
