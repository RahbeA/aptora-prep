import { BookOpen, ChevronDown, ChevronRight, Info, PencilLine, RotateCcw, TrendingDown, TrendingUp } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";
import { AppShell } from "../../components/app/AppShell";
import { AnswerChoice } from "../../components/ds/controls";
import { CardSkeleton, ErrorState } from "../../components/ds/feedback";
import { ApiError } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import { PickLink } from "../../components/app/PickLink";
import { knowledgeApi, pickHeading, type DxPriority, type Pick } from "../../lib/knowledge";
import { fmtDate, learning, type ActDxResults, type PlanItem, type Results as R } from "../../lib/learning";
import { daysUntil, goalLine } from "../../lib/resultsSummary";
import { paths } from "../../routes";
import { DataTable } from "../../components/ds/table";
import { Prose, withRadicals } from "../../components/ds/prose";
import { ReviewPassage, markedText } from "../../components/app/ReviewPassage";

const PLAN_ICON = { lesson: BookOpen, practice: PencilLine, review: RotateCcw };

export function PlanLink({ item }: { item: PlanItem }) {
  const Icon = PLAN_ICON[item.kind];
  const label = { lesson: "Lesson:", practice: "Practice:", review: "" }[item.kind];
  const title = label ? item.title.replace(/^(Lesson|Practice): /, "") : item.title;
  return (
    <Link to={item.to} className="flex items-center gap-2.5 rounded-xl bg-white px-3 py-2.5 text-sm text-navy hover:bg-slate-50">
      <Icon className="size-4 shrink-0 text-blue-deep" aria-hidden="true" />
      <span className="flex-1">{label && <strong>{label} </strong>}{title}</span>
      <span className="text-sm text-slate">{item.meta.split(" · ").pop()}</span>
    </Link>
  );
}

const barColor = (pct: number) => (pct >= 85 ? "bg-navy" : pct >= 60 ? "bg-blue" : pct >= 50 ? "bg-red-400" : "bg-red-500");

export default function Results() {
  const { id } = useParams();
  const [r, setR] = useState<R | ActDxResults | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    learning.actDxResults(id!).then(setR, () =>
      learning.results(id!).then(setR, (e) => setError(e instanceof ApiError && e.status === 404 ? "These results don't exist." : "We couldn't load your results.")),
    );
  }, [id]);
  useEffect(() => {
    // The ACT view opens its review and scrolls to it itself, once the review is in the page.
    if (r && !("review" in r) && location.hash === "#missed") document.getElementById("missed")?.scrollIntoView();
  }, [r]);

  return (
    <AppShell role="student">
      {error ? <ErrorState title={error} onRetry={() => location.reload()} /> : !r ? <CardSkeleton /> : "review" in r && r.result ? <ActResultsView r={r as ActDxResults} /> : <ResultsView r={r as R} />}
    </AppShell>
  );
}

function ResultsView({ r }: { r: R }) {
  const isAct = r.exam === "act";
  const pct = r.total ? Math.round((r.correct / r.total) * 100) : 0;
  const used = r.seconds_used;
  const prev = r.history.length > 1 ? r.history[r.history.length - 2].mid : null;
  const scaleMin = isAct ? 1 : 400;
  const scaleMax = isAct ? 36 : 1600;
  const h = (v: number) => `${Math.max(8, ((v - scaleMin) / (scaleMax - scaleMin)) * 100)}%`;

  return (
    <div className="flex flex-col gap-5">
      <nav aria-label="Breadcrumb" className="flex items-center gap-1.5 text-sm text-slate">
        <Link to={paths.dashboard} className="hover:text-navy">Home</Link>
        <ChevronRight className="size-3.5" aria-hidden="true" />
        <span className="font-semibold text-navy" aria-current="page">{r.exam_label} diagnostic results</span>
      </nav>

      <section className="sheet-dark flex flex-wrap items-center gap-7 rounded-[20px] bg-navy p-7 text-white">
        <div className="flex flex-[1_1_320px] flex-col gap-2">
          <span className="text-sm font-bold tracking-[0.07em] text-blue-300">{r.exam_label} DIAGNOSTIC · {fmtDate(r.date, { month: "short", day: "numeric", year: "numeric" }).toUpperCase()}</span>
          <h1 className="font-display text-[clamp(44px,6vw,64px)] font-extrabold leading-none tracking-[-0.03em]">{r.low}–{r.high}</h1>
          <span className="text-sm text-slate-300">
            Practice score range · midpoint {r.mid}
            {prev !== null && ` · ${r.mid - prev >= 0 ? "+" : ""}${r.mid - prev} since last time`}
          </span>
          <span className="mt-1 flex items-center gap-1.5 text-sm text-slate-400">
            <Info className="size-[13px] shrink-0" aria-hidden="true" />
            Estimated from {r.total} Aptora questions, so the range is wide. Not an official or predicted {r.exam_label} score.
          </span>
        </div>
        <div className="grid flex-[1_1_360px] grid-cols-3 gap-2.5">
          {[
            ["Accuracy", `${pct}%`, `${r.correct} of ${r.total}`],
            ["Time", used >= 60 ? `${Math.floor(used / 60)}m ${used % 60}s` : `${used}s`, "time used"],
            ["Skills moved", String(r.skills_moved), "to Familiar"],
          ].map(([k, v, sub]) => (
            <div key={k} className="rounded-[14px] bg-white/7 p-3.5">
              <p className="text-sm text-blue-300">{k}</p>
              <p className="mt-1 font-display text-[26px] font-extrabold">{v}</p>
              <p className="mt-0.5 text-sm text-slate-300">{sub}</p>
            </div>
          ))}
        </div>
      </section>

      <div className="flex flex-wrap items-start gap-4">
        <section className="flex min-w-0 flex-[2_1_520px] flex-col gap-4 rounded-2xl border border-line bg-white p-5" aria-labelledby="domains-title">
          <h2 id="domains-title" className="text-lg font-extrabold">Performance by domain</h2>
          {r.sections.map((s, si) => (
            <div key={s.name} className="flex flex-col gap-4">
              <p className={`text-sm font-bold tracking-[0.06em] text-slate-400 ${si ? "mt-2" : ""}`}>{s.name.toUpperCase()} · {s.score}</p>
              {s.domains.map((d) => {
                const p = Math.round((d.correct / d.total) * 100);
                return (
                  <div key={d.name} className="flex flex-col gap-1.5">
                    <span className="flex justify-between text-sm">
                      <span className="font-semibold">{d.name}</span>
                      <span className={p < 60 ? "font-semibold text-red-600" : "text-slate"}>{d.correct}/{d.total} · {p}%</span>
                    </span>
                    <span className="h-2 rounded-[5px] bg-sky" role="img" aria-label={`${d.name}: ${p}% correct`}>
                      <span className={`block h-full rounded-[5px] ${barColor(p)}`} style={{ width: `${Math.max(p, 2)}%` }} />
                    </span>
                  </div>
                );
              })}
            </div>
          ))}
        </section>

        <section className="flex min-w-0 flex-[1_1_300px] flex-col gap-3.5 rounded-2xl border border-line bg-white p-5" aria-labelledby="compare-title">
          <h2 id="compare-title" className="text-lg font-extrabold">Compared with before</h2>
          <div className="flex h-[170px] items-end gap-[18px] border-b border-line px-2" role="img" aria-label={`Practice score midpoints: ${r.history.map((x) => x.mid).join(", ")}${r.goal ? `. Goal ${r.goal}.` : ""}`}>
            {r.history.slice(-3).map((x) => (
              <div key={x.id} className="flex h-full flex-1 flex-col items-center justify-end gap-1.5">
                <span className={`text-sm font-bold ${x.id === r.id ? "text-blue-deep" : ""}`}>{x.mid}</span>
                <div className={`w-full max-w-14 rounded-t-lg ${x.id === r.id ? "bg-blue-deep" : "bg-blue-300"}`} style={{ height: h(x.mid) }} />
              </div>
            ))}
            {r.goal && (
              <div className="flex h-full flex-1 flex-col items-center justify-end gap-1.5">
                <span className="text-sm font-bold text-slate-400">Goal</span>
                <div className="grid w-full max-w-14 place-items-center rounded-t-lg border-[1.5px] border-b-0 border-dashed border-slate-400 text-sm font-bold text-slate" style={{ height: h(r.goal) }}>{r.goal}</div>
              </div>
            )}
          </div>
          <div className="flex gap-[18px] px-2 text-center text-[11px] text-slate">
            {r.history.slice(-3).map((x) => (
              <span key={x.id} className={`flex-1 ${x.id === r.id ? "font-semibold text-navy" : ""}`}>{x.id === r.id ? "This test" : x.label}<br />{fmtDate(x.date, { month: "short", day: "numeric" })}</span>
            ))}
            {r.goal && <span className="flex-1">Target{r.test_date && <><br />{fmtDate(r.test_date, { month: "short", day: "numeric" })}</>}</span>}
          </div>
          <p className="text-sm leading-normal text-slate-600">
            Midpoints shown. {r.history.length < 2 ? "Take practice tests to see your progress here." : ""}
            {!r.goal && <> <Link to={`${paths.onboarding}?step=2`} className="font-semibold text-blue-deep">Set a target score</Link> to see your goal.</>}
          </p>
        </section>
      </div>

      <div className="flex flex-wrap gap-4">
        <section className="flex min-w-0 flex-[1_1_300px] flex-col gap-2.5 rounded-2xl border border-line bg-white p-5">
          <h2 className="flex items-center gap-2 text-[17px] font-extrabold"><TrendingUp className="size-[18px] text-green-600" aria-hidden="true" />Strengths</h2>
          {r.strengths.length ? r.strengths.map((s) => (
            <p key={s.name} className="flex justify-between text-sm"><span>{s.name}</span><strong>{s.correct}/{s.total}</strong></p>
          )) : <p className="text-sm text-slate">None yet. Every skill here has room to grow.</p>}
        </section>
        <section className="flex min-w-0 flex-[1_1_300px] flex-col gap-2.5 rounded-2xl border border-line bg-white p-5">
          <h2 className="flex items-center gap-2 text-[17px] font-extrabold"><TrendingDown className="size-[18px] text-red-600" aria-hidden="true" />Needs work</h2>
          {r.needs_work.length ? r.needs_work.map((s) => (
            <p key={s.name} className="flex justify-between text-sm"><span>{s.name}</span><strong>{s.correct}/{s.total}</strong></p>
          )) : <p className="text-sm text-slate">Nothing missed. Impressive.</p>}
        </section>
        <section className="flex min-w-0 flex-[1.4_1_360px] flex-col gap-2.5 rounded-2xl border border-[#dbe8fe] bg-sky p-5">
          <h2 className="text-[17px] font-extrabold">Added to your plan</h2>
          {r.plan.length ? r.plan.map((p) => <PlanLink key={p.title} item={p} />) : <p className="text-sm text-slate-600">You got everything right. Your plan starts with new material.</p>}
          <Link to={paths.dashboard} className="btn btn-primary mt-1 min-h-11">Go to my dashboard</Link>
        </section>
      </div>

      {r.missed.length > 0 && (
        <section id="missed" className="flex scroll-mt-20 flex-col gap-4" aria-labelledby="missed-title">
          <h2 id="missed-title" className="text-[22px] font-extrabold">Missed questions ({r.missed.length})</h2>
          {r.missed.map((m) => (
            <article key={m.n} className="flex flex-col gap-3.5 rounded-2xl border border-line bg-white p-5">
              <p className="text-sm font-semibold text-slate">Question {m.n} · {m.skill}</p>
              {(m.passage || m.table) && (
                <details className="rounded-xl bg-slate-50 px-4 py-3">
                  <summary className="cursor-pointer text-sm font-semibold text-slate-600">Show passage</summary>
                  {m.passage && <Prose text={m.passage} className="mt-3 font-passage leading-[1.8] text-slate-800" />}
                  {m.table && <DataTable table={m.table} caption={m.table.caption} />}
                </details>
              )}
              <Prose text={m.prompt} className="font-medium leading-relaxed" />
              {m.spr ? (
                <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1.5 text-sm">
                  <dt className="font-semibold text-slate-600">Your answer</dt>
                  <dd className={m.yours_text ? "font-semibold text-red-600" : "text-slate"}>{m.yours_text ?? "Left blank"}</dd>
                  <dt className="font-semibold text-slate-600">Correct answer</dt>
                  <dd className="font-semibold text-green-700">{m.answer_text}</dd>
                </dl>
              ) : (
              <div className="flex flex-col gap-2">
                {m.choices.map((c, k) => (
                  <AnswerChoice key={k} letter={"ABCD"[k]} disabled state={k === m.answer ? "correct" : k === m.yours ? "incorrect" : "default"}>
                    {c}
                    {k === m.yours && <span className="ml-2 text-sm font-semibold text-red-600">Your answer</span>}
                  </AnswerChoice>
                ))}
                {m.yours === null && <p className="text-sm font-semibold text-slate">You left this one blank.</p>}
              </div>
              )}
              {m.trap && <p className="text-sm text-slate-600"><strong className="text-navy">Likely slip: </strong>{m.trap}</p>}
              <p className="rounded-xl bg-sky p-3.5 text-sm leading-relaxed"><strong>Why: </strong>{m.explanation}</p>
            </article>
          ))}
        </section>
      )}
    </div>
  );
}

// Plain words for each skill's standing. The server keys stay as they are.
const STATUS_LABEL: Record<string, string> = {
  strong: "Strong",
  on_track: "Good",
  watch: "Needs practice",
  focus: "Work on this first",
};

const titleCase = (s: string) => (s ? s[0].toUpperCase() + s.slice(1) : s);
const basedOn = (n: number) => `${n} ${n === 1 ? "question" : "questions"}`;
const SCIENCE_BAND: Record<string, string> = { strong: "Strong", "on track": "On track", developing: "Developing" };
const scienceBand = (band?: string) => (band && SCIENCE_BAND[band]) || (band ? titleCase(band) : "band");

const toggleCls = "flex min-h-12 w-full cursor-pointer items-center justify-between gap-3 rounded-2xl border border-line bg-white px-5 py-3 text-left text-base font-bold text-navy hover:bg-slate-50";

function ActResultsView({ r }: { r: ActDxResults }) {
  const res = r.result;
  const comp = res.composite;
  const lo = comp?.range?.[0] ?? res.low;
  const hi = comp?.range?.[1] ?? res.high;
  const mid = comp?.estimate ?? res.mid;
  const secs = res.sections || {};
  const pacing = res.pacing?.summary;
  const paceNote =
    pacing === "rushing"
      ? "Several answers were very fast and wrong, which usually means rushing."
      : pacing === "running_out"
        ? "You were running out of time in at least one section."
        : null;
  const { user } = useAuth();
  const [missedOnly, setMissedOnly] = useState(true);
  const [reviewOpen, setReviewOpen] = useState(() => typeof location !== "undefined" && location.hash === "#missed");
  const [skillsOpen, setSkillsOpen] = useState(false);
  // Each priority's pick on the live knowledge model, and today's plan for "Start my plan". Either may be
  // unavailable (another viewer, plan off); the priorities then stay plain text and the CTA opens the home hub.
  const [links, setLinks] = useState<Record<string, Pick>>({});
  const [firstStep, setFirstStep] = useState<Pick | null>(null);
  // Goal and test date from onboarding, for the lead line. Left out when not set or not loadable.
  const [goal, setGoal] = useState<{ target: number | null; days: number | null }>({ target: null, days: null });
  useEffect(() => {
    let live = true;
    knowledgeApi.dxPriorities(r.id).then((d) => {
      if (live) setLinks(Object.fromEntries(d.priorities.filter((p: DxPriority) => p.pick).map((p) => [`${p.section}/${p.category}`, p.pick!])));
    }, () => {});
    knowledgeApi.plan().then((p) => live && p.enabled && p.items[0] && setFirstStep(p.items[0]), () => {});
    learning.profile().then(({ profile }) => live && setGoal({ target: profile.target_score, days: daysUntil(profile.test_date) }), () => {});
    return () => { live = false; };
  }, [r.id]);
  // A #missed link (on arrival or while on the page) opens the review, then scrolls to it once it has rendered.
  const [toReview, setToReview] = useState(reviewOpen);
  useEffect(() => {
    const onHash = () => {
      if (location.hash !== "#missed") return;
      setReviewOpen(true);
      setToReview(true);
    };
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);
  useEffect(() => {
    if (!toReview || !reviewOpen) return;
    document.getElementById("missed")?.scrollIntoView();
    setToReview(false);
  }, [toReview, reviewOpen]);
  const missed = r.review.filter((m) => !m.correct);
  const canFilter = missed.length > 0 && missed.length < r.review.length;
  const shown = missedOnly && canFilter ? missed : r.review;
  const skills = (res.categories || []).filter((c) => c.status !== "not_tested");
  const name = user?.first_name?.trim();
  return (
    <div className="flex flex-col gap-4" data-testid="act-results">
      <nav aria-label="Breadcrumb" className="hidden items-center gap-1.5 text-sm text-slate sm:flex">
        <Link to={paths.dashboard} className="-my-3 py-3 hover:text-navy">Home</Link>
        <ChevronRight className="size-3.5" aria-hidden="true" />
        <span className="font-semibold text-navy" aria-current="page">ACT diagnostic results</span>
      </nav>
      <section className="sheet-dark flex flex-col gap-1 rounded-[20px] bg-navy p-4 text-white sm:gap-1.5 sm:p-7" data-testid="results-summary">
        <span className="text-sm font-bold tracking-[0.05em] text-blue-300">ACT DIAGNOSTIC · ESTIMATE</span>
        <h1 className="font-display text-[clamp(24px,5vw,44px)] font-extrabold leading-tight tracking-[-0.02em]" data-testid="composite-score">
          {name ? `${name}, you're` : "You're"} at about {mid}.
        </h1>
        <p className="text-base text-white" data-testid="goal-line">{goalLine(goal.target, goal.days, typeof mid === "number" ? mid : null)}</p>
        <p className="text-sm text-slate-300">
          <span data-testid="composite-range">Likely between {lo} and {hi}</span>. This is an Aptora estimate, not an official ACT score.
        </p>
      </section>
      <section className="rounded-2xl border border-line bg-white p-4 sm:p-5">
        <h2 className="mb-2.5 text-lg font-extrabold">Start with these</h2>
        <ul className="flex flex-col gap-2" data-testid="priorities">
          {(res.priorities?.focus_first || []).slice(0, 3).map((p) => {
            const pick = links[`${p.section}/${p.category}`];
            const row = (
              <>
                <span className="flex min-w-0 flex-1 flex-col gap-0.5">
                  <span className="font-semibold">{p.label}</span>
                  {pick && <span className="text-sm text-blue-deep">{pickHeading(pick)}</span>}
                </span>
                {/* On a phone the points sit on their own line under the names, so each row stays short. */}
                <span className="order-last basis-full sm:order-none sm:shrink-0 sm:basis-auto">+{p.est_section_gain} {titleCase(p.section)} points</span>
                {pick && <ChevronRight className="size-4 shrink-0 text-slate-400 sm:order-last" aria-hidden="true" />}
              </>
            );
            return (
              <li key={p.label}>
                {pick ? (
                  <PickLink pick={pick} testId="priority-link" className="flex min-h-11 flex-wrap items-center justify-between gap-x-2 gap-y-0.5 rounded-xl border border-line px-3 py-2 text-sm text-navy hover:bg-slate-50 sm:gap-2 sm:py-2.5">{row}</PickLink>
                ) : (
                  <div className="flex flex-wrap items-center justify-between gap-x-2 gap-y-0.5 px-3 py-2 text-sm sm:gap-2 sm:py-2.5">{row}</div>
                )}
              </li>
            );
          })}
        </ul>
        {/* Below 900px the bottom tabs (4rem tall, safe-area inset included) cover the page's foot: the button sticks
            just above them while this card is on screen, so it is always fully visible. It stays in the flow,
            so nothing ends up hidden behind it. */}
        <StartPlan first={firstStep} className="mt-3 w-full sm:w-auto max-[899px]:sticky max-[899px]:bottom-[4.5rem] max-[899px]:z-10 max-[899px]:shadow-[0_3px_0_#1b46a8,0_0_0_6px_#fff]" />
        <p className="mt-2.5 text-sm text-slate">The points are likely gains, not guarantees.</p>
      </section>
      <section className="grid grid-cols-[repeat(auto-fit,minmax(96px,1fr))] gap-3" data-testid="section-scores">
        {(["english", "math", "reading"] as const).map((k) => {
          const s = secs[k];
          if (!s) return null;
          return (
            <div key={k} className="rounded-2xl border border-line bg-white p-4" data-testid={`section-${k}`}>
              <p className="text-sm font-semibold text-slate">{titleCase(k)}</p>
              <p className="font-display text-2xl font-extrabold" data-testid={`section-${k}-score`}>{s.estimate ?? "-"}</p>
            </div>
          );
        })}
        {secs.science && (
          <div className="rounded-2xl border border-line bg-white p-4" data-testid="section-science">
            <p className="text-sm font-semibold text-slate">Science</p>
            <p className="font-display text-2xl font-extrabold">{scienceBand(secs.science.band)}</p>
            <p className="text-sm text-slate">Not in the composite</p>
          </div>
        )}
      </section>
      {(res.traps?.habits || []).length > 0 && (
        <section className="rounded-2xl border border-line bg-white p-5">
          <h2 className="text-lg font-extrabold">Trap habits</h2>
          <ul className="list-disc pl-5 text-sm leading-relaxed text-slate-700">
            {res.traps!.habits.map((h) => <li key={h.description}>{h.description}</li>)}
          </ul>
        </section>
      )}
      {paceNote && <p className="rounded-xl bg-amber-50 px-4 py-3 text-sm text-amber-900" data-testid="pacing">{paceNote}</p>}
      {skills.length > 0 && (
        <section className="flex flex-col gap-3" data-testid="categories">
          <h2 aria-label="Skills">
            <button type="button" className={toggleCls} aria-expanded={skillsOpen} aria-controls="all-skills" onClick={() => setSkillsOpen((v) => !v)} data-testid="toggle-skills">
              {skillsOpen ? "Hide skills" : `See all skills (${skills.length})`}
              <ChevronDown className={`size-5 shrink-0 text-slate-400 transition-transform ${skillsOpen ? "rotate-180" : ""}`} aria-hidden="true" />
            </button>
          </h2>
          {/* Kept in the page while closed so the list is one tap away and never refetched. */}
          <div id="all-skills" data-testid="all-skills" hidden={!skillsOpen} className="rounded-2xl border border-line bg-white p-5">
            <p className="mb-3 text-sm text-slate">Each skill had only a few questions, so treat these as a first read.</p>
            <ul className="flex flex-col gap-2.5">
              {skills.map((c) => (
                <li key={`${c.section}-${c.category}`} className="flex flex-wrap justify-between gap-x-2 text-sm">
                  <span className="font-semibold">{c.label}</span>
                  <span className="text-slate">{STATUS_LABEL[c.status] || titleCase(c.status.replace(/_/g, " "))} · {basedOn(c.questions)}</span>
                </li>
              ))}
            </ul>
          </div>
        </section>
      )}
      <section id="missed" className="flex scroll-mt-20 flex-col gap-4" data-testid="answer-review">
        <h2 aria-label="Answer review">
          <button type="button" className={toggleCls} aria-expanded={reviewOpen} onClick={() => setReviewOpen((v) => !v)} data-testid="toggle-review">
            {reviewOpen ? "Hide answers" : missed.length > 0 ? `Review your answers (${missed.length} missed)` : `Review your answers (${r.review.length})`}
            <ChevronDown className={`size-5 shrink-0 text-slate-400 transition-transform ${reviewOpen ? "rotate-180" : ""}`} aria-hidden="true" />
          </button>
        </h2>
        {reviewOpen && canFilter && (
          <div role="group" aria-label="Show" className="flex self-start rounded-full border border-line bg-white p-0.5 text-sm font-semibold">
            {[[true, `Missed (${missed.length})`], [false, `All (${r.review.length})`]].map(([on, label]) => (
              <button key={String(on)} type="button" aria-pressed={missedOnly === on} onClick={() => setMissedOnly(on as boolean)} className={`min-h-11 cursor-pointer rounded-full px-4 py-1.5 ${missedOnly === on ? "bg-navy text-white" : "text-slate-600 hover:text-navy"}`}>
                {label as string}
              </button>
            ))}
          </div>
        )}
        {reviewOpen && shown.map((m) => (
          <article key={m.id} className="flex flex-col gap-3 rounded-2xl border border-line bg-white p-5" data-testid={`review-${m.section_key}-q${m.num}`}>
            <p className="text-sm font-semibold text-slate">{m.section} · Q{m.num} · {m.category}</p>
            {(m.section_key === "english" || m.section_key === "reading" || m.section_key === "science") && m.passage && (
              <details data-testid={`show-passage-${m.section_key}-q${m.num}`}>
                <summary className="cursor-pointer text-sm font-semibold text-blue-deep">Show passage</summary>
                <ReviewPassage passage={m.passage} />
              </details>
            )}
            <p className="font-medium">{markedText(m.stem)}</p>
            {m.section_key === "math" && m.table && (
              <div className="overflow-x-auto" data-testid={`review-table-${m.num}`}>
                <DataTable table={m.table} />
              </div>
            )}
            <div className="flex flex-col gap-2">
              {m.choices.map((c, k) => (
                <AnswerChoice key={k} letter={m.letters[k]} disabled state={m.letters[k] === m.answer ? "correct" : m.letters[k] === m.yours ? "incorrect" : "default"}>
                  {withRadicals(c)}
                  {m.letters[k] === m.yours && m.yours !== m.answer && <span className="ml-2 text-sm font-semibold text-red-600">Your answer</span>}
                </AnswerChoice>
              ))}
              {m.yours === null && <p className="text-sm font-semibold text-slate">You left this one blank.</p>}
            </div>
            <p className="rounded-xl bg-sky p-3.5 text-sm"><strong>Why: </strong>{withRadicals(m.explanation)}</p>
            {m.trap && <p className="text-sm text-slate-600">{m.trap}</p>}
          </article>
        ))}
      </section>
      <div className="flex flex-wrap gap-2.5">
        <StartPlan first={firstStep} />
        <Link to={paths.dashboard} className="btn btn-secondary min-h-12" data-testid="to-dashboard">Go to my dashboard</Link>
      </div>
    </div>
  );
}

/** "Start my plan": today's first plan step when plan v1 has one, else the home hub, where the plan lives. */
function StartPlan({ first, className = "" }: { first: Pick | null; className?: string }) {
  const cls = `btn btn-primary min-h-12 ${className}`;
  return first ? (
    <PickLink pick={first} testId="start-plan" className={cls}>Start my plan</PickLink>
  ) : (
    <Link to={paths.dashboard} className={cls} data-testid="start-plan">Start my plan</Link>
  );
}
