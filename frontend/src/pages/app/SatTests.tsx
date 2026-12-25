import { ArrowLeft, Check, Minus, X } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router";
import { AppShell } from "../../components/app/AppShell";
import { SectionTabs } from "../../components/app/SectionTabs";
import { AnswerChoice } from "../../components/ds/controls";
import { CardSkeleton, ErrorState, useToast } from "../../components/ds/feedback";
import { withRadicals } from "../../components/ds/prose";
import { DataTable } from "../../components/ds/table";
import { useTitle } from "../../components/learn/bits";
import { ApiError } from "../../lib/api";
import { useLoad } from "../../lib/courses";
import { learning, type SatPassage, type SatReviewItem, type SatSectionKey, type SatTestForm, type SatTestResults } from "../../lib/learning";
import { paths } from "../../routes";

const SHORT: Record<SatSectionKey, string> = { reading_writing: "Reading and Writing", math: "Math" };
const hm = (min: number) => (min >= 60 ? `${Math.floor(min / 60)} hr ${min % 60} min` : `${min} min`);

/** The SAT practice forms: start or resume a full-length test or one section. */
export default function SatTestsPage() {
  return (
    <AppShell role="student">
      <div className="flex flex-col gap-[22px]">
        <SectionTabs group="practice" />
        <div>
          <Link to={paths.assessments} className="inline-flex items-center gap-1.5 text-sm font-semibold"><ArrowLeft className="size-4" aria-hidden="true" />All tests</Link>
          <h1 className="mt-2 text-[34px] font-extrabold tracking-[-0.025em]">SAT practice tests</h1>
          <p className="mt-1.5 max-w-[640px] text-slate">
            Each test has Reading and Writing, then Math, in two timed modules each. Module 2 gets easier or harder depending on how module 1 went, as on the real SAT. Your answers save as you go, and the clock keeps running if you close the tab. Scores are practice estimates, not official SAT scores.
          </p>
        </div>
        <Catalog />
      </div>
    </AppShell>
  );
}

function Catalog() {
  const { data, error, reload } = useLoad("sat-tests", learning.satTests);
  const navigate = useNavigate();
  const toast = useToast();
  const [busy, setBusy] = useState("");
  const [needsPro, setNeedsPro] = useState(false);
  useEffect(() => {
    if (data?.access.can_start_full) setNeedsPro(false);
  }, [data]);
  useTitle("SAT practice tests");
  if (error) return <ErrorState title="Couldn't load the practice tests" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  // As on the ACT page: never locked while Pro can't be bought, and a pro_required reply always locks.
  const locked = needsPro || (data.access.available && !data.access.can_start_full);
  const start = async (form: string, section?: SatSectionKey) => {
    setBusy(`${form}:${section || "full"}`);
    try {
      const { id } = await learning.satTestStart(form, section);
      navigate(paths.satTest(id));
    } catch (e) {
      if (e instanceof ApiError && e.status === 403 && e.fields.code === "pro_required") {
        setNeedsPro(true);
        reload();
      } else toast.show({ tone: "dark", text: "Couldn't start the test. Try again." });
      setBusy("");
    }
  };
  if (!data.forms.length) return <p className="text-slate">No SAT practice tests are available yet.</p>;
  return (
    <>
      {locked && (
        <div role="status" className="flex flex-wrap items-center justify-between gap-3 rounded-[18px] border border-line bg-sky/60 p-5" data-testid="full-test-upgrade">
          <p className="text-sm text-navy">
            <strong>You've used your free full-length test.</strong> The Free plan includes {data.access.free_full_tests === 1 ? "one" : data.access.free_full_tests}, ACT or SAT. Upgrade to Pro to take every full-length test. Section tests and any test you've already started stay open to you.
          </p>
          <Link to={`${paths.settings}#subscription`} className="btn btn-primary btn-sm">See Pro</Link>
        </div>
      )}
      <section className="grid gap-3.5 [grid-template-columns:repeat(auto-fill,minmax(300px,1fr))]">
        {data.forms.map((f) => <FormCard key={f.code} form={f} busy={busy} onStart={start} fullLocked={locked} />)}
      </section>
    </>
  );
}

function FormCard({ form, busy, onStart, fullLocked }: { form: SatTestForm; busy: string; onStart: (form: string, section?: SatSectionKey) => void; fullLocked: boolean }) {
  const minutes = form.sections.reduce((n, s) => n + s.minutes, 0);
  const questions = form.sections.reduce((n, s) => n + s.questions, 0);
  const openFull = form.open.find((o) => o.kind === "full_length");
  const best = form.done.filter((d) => d.total != null).sort((a, b) => (b.date || "").localeCompare(a.date || ""))[0];
  return (
    <article className="flex flex-col gap-3 rounded-[18px] border border-line bg-white p-5" data-testid={`sat-form-${form.code}`}>
      <div className="flex items-baseline justify-between gap-2">
        <h2 className="text-xl font-extrabold">Practice test {form.code}</h2>
        {best && <Link to={paths.satTestResults(best.id)} className="text-[13px] font-semibold">Last score {best.total}</Link>}
      </div>
      <p className="text-sm text-slate">{hm(minutes)} · {questions} questions</p>
      {openFull ? (
        <Link to={paths.satTest(openFull.id)} className="btn btn-primary min-h-11">Resume full test</Link>
      ) : fullLocked ? (
        <Link to={`${paths.settings}#subscription`} className="btn btn-secondary min-h-11" aria-label={`Full test ${form.code} is part of Pro. See Pro.`}>Full test · Pro</Link>
      ) : (
        <button type="button" disabled={!!busy} aria-busy={busy === `${form.code}:full`} onClick={() => onStart(form.code)} className="btn btn-primary min-h-11">
          {busy === `${form.code}:full` ? "Starting…" : "Start full test"}
        </button>
      )}
      <div className="flex flex-wrap gap-2" role="group" aria-label={`Section tests on ${form.code}`}>
        {form.sections.map((s) => {
          const open = form.open.find((o) => o.kind === "section" && o.section === s.slug);
          return open ? (
            <Link key={s.key} to={paths.satTest(open.id)} className="btn btn-secondary btn-sm">Resume {SHORT[s.key]}</Link>
          ) : (
            <button key={s.key} type="button" disabled={!!busy} onClick={() => onStart(form.code, s.key)} className="btn btn-secondary btn-sm"
              aria-label={`Start the ${SHORT[s.key]} section test, ${s.minutes} minutes`}>
              {SHORT[s.key]} · {s.minutes} min
            </button>
          );
        })}
      </div>
    </article>
  );
}

/** Scores for one finished sitting. */
export function SatTestResultsPage() {
  const { id = "" } = useParams();
  const { data, error, reload } = useLoad(`sat-test-results-${id}`, () => learning.satTestResults(id));
  useTitle("Practice test results");
  return (
    <AppShell role="student">
      <div className="flex flex-col gap-[22px]">
        <Link to={paths.satTests} className="inline-flex items-center gap-1.5 text-sm font-semibold"><ArrowLeft className="size-4" aria-hidden="true" />SAT practice tests</Link>
        {error ? <ErrorState title="Couldn't load these results" onRetry={reload} /> : !data ? <CardSkeleton /> : <Results r={data} />}
      </div>
    </AppShell>
  );
}

const secs = (ms: number | null) => (ms == null ? "n/a" : ms < 60_000 ? `${Math.round(ms / 1000)}s` : `${Math.floor(ms / 60_000)}m ${String(Math.round((ms % 60_000) / 1000)).padStart(2, "0")}s`);
type Filter = "all" | "missed" | "flagged" | "guessed" | "slow";

function Results({ r }: { r: SatTestResults }) {
  const full = r.kind === "full_length";
  const headline = full ? r.total_score : r.sections[0]?.scale;
  const pace = Object.fromEntries(r.sections.map((s) => [s.key, s.pace_seconds]));
  // "Slow": more than twice the SAT's time per question for that section.
  const slow = (m: SatReviewItem) => m.time_ms != null && pace[m.section] != null && m.time_ms > 2000 * (pace[m.section] as number);
  const [section, setSection] = useState<string>("all");
  const [filter, setFilter] = useState<Filter>("missed");
  const inSection = r.review.filter((m) => section === "all" || m.section === section);
  const test: Record<Filter, (m: SatReviewItem) => boolean> = {
    all: () => true, missed: (m) => !m.correct, flagged: (m) => m.flagged, guessed: (m) => m.guessed, slow,
  };
  const shown = inSection.filter(test[filter]);
  const counts = Object.fromEntries((Object.keys(test) as Filter[]).map((f) => [f, inSection.filter(test[f]).length])) as Record<Filter, number>;
  return (
    <>
      <section className="flex flex-col gap-2 rounded-[18px] bg-navy p-[22px] text-white" data-testid="sat-test-score">
        <span className="text-xs font-semibold text-[#93c5fd]">
          Practice test {r.form} · {full ? "Full-length" : `${SHORT[r.sections[0]?.key] || ""} section`}
          {r.submitted_at ? ` · ${new Date(r.submitted_at).toLocaleDateString("en-US", { month: "short", day: "numeric" })}` : ""}
        </span>
        <span className="font-display text-[48px] font-extrabold tabular-nums">{headline ?? "n/a"}</span>
        <span className="text-[13px] text-slate-300">
          {full ? "Total score, 400 to 1600: your Reading and Writing score plus your Math score." : "Section score, 200 to 800."}
          {r.estimated && <strong className="ml-1 rounded-full bg-white/15 px-2 py-0.5 text-xs font-semibold text-white" data-testid="estimated">Estimated</strong>}
        </span>
        <span className="text-[13px] text-slate-300">Practice estimate, not an official SAT score. {r.correct} of {r.total} questions right.</span>
      </section>
      <section className="overflow-x-auto rounded-2xl border border-line bg-white" data-testid="sat-test-sections" tabIndex={0} role="region" aria-label="Section scores">
        <table className="w-full border-collapse text-sm">
          <thead>
            <tr className="bg-canvas text-left text-xs text-slate">
              {["Section", "Score", "Correct", "Answered", "Module 2", "Time used", "Per question", "SAT pace"].map((h) => <th key={h} scope="col" className="whitespace-nowrap px-[18px] py-3 font-semibold">{h}</th>)}
            </tr>
          </thead>
          <tbody>
            {r.sections.map((s) => (
              <tr key={s.key} className="border-t border-slate-100">
                <td className="px-[18px] py-3.5 font-semibold">{s.name}</td>
                <td className="px-[18px] py-3.5 font-semibold tabular-nums">{s.scale}</td>
                <td className="px-[18px] py-3.5 tabular-nums">{s.raw} of {s.max_raw}</td>
                <td className="px-[18px] py-3.5 tabular-nums">{s.answered} of {s.questions}</td>
                <td className="px-[18px] py-3.5 text-slate-600">{s.tier === "harder" ? "Harder" : s.tier === "easier" ? "Easier" : "n/a"}</td>
                <td className="px-[18px] py-3.5 tabular-nums text-slate-600">{s.seconds != null ? `${Math.round(s.seconds / 60)} min` : "n/a"}</td>
                <td className={`px-[18px] py-3.5 tabular-nums ${s.avg_seconds != null && s.pace_seconds != null && s.avg_seconds > s.pace_seconds ? "font-semibold text-amber-700" : "text-slate-600"}`}>{s.avg_seconds != null ? `${s.avg_seconds}s` : "n/a"}</td>
                <td className="px-[18px] py-3.5 tabular-nums text-slate-600">{s.pace_seconds != null ? `${s.pace_seconds}s` : "n/a"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      {r.timed_out.length > 0 && <p className="text-xs text-amber-700">Time ran out on {r.timed_out.length === 1 ? "one module" : `${r.timed_out.length} modules`}, so they were submitted for you.</p>}
      {r.estimated && <p className="text-xs text-slate">The raw-to-scale conversions for this practice form are our estimates, set by which module 2 you took and how many questions you got right.</p>}

      {r.skills_missed.length > 0 && (
        <section className="flex flex-col gap-3" data-testid="skills-missed">
          <h2 className="text-[22px] font-extrabold">Skills to work on</h2>
          <ul className="grid gap-2 [grid-template-columns:repeat(auto-fill,minmax(260px,1fr))]">
            {r.skills_missed.map((m) => (
              <li key={m.slug} className="flex items-center justify-between gap-3 rounded-xl border border-line bg-white px-4 py-3">
                <div className="min-w-0">
                  {m.page ? <Link to={paths.skill(m.slug)} className="font-semibold">{m.name}</Link> : <span className="font-semibold">{m.name}</span>}
                  <p className="text-xs text-slate">{SHORT[m.section]} · missed {m.missed} of {m.total}{m.blank ? ` (${m.blank} blank)` : ""}</p>
                </div>
                <button type="button" className="btn btn-ghost btn-sm shrink-0" onClick={() => { setSection(m.section); setFilter("missed"); document.getElementById("answer-review")?.scrollIntoView({ block: "start" }); }}>Review</button>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section id="answer-review" className="flex scroll-mt-4 flex-col gap-3" data-testid="answer-review">
        <h2 className="text-[22px] font-extrabold">Answer review</h2>
        <div className="flex flex-wrap items-center gap-2">
          {full && (
            <select aria-label="Section" value={section} onChange={(e) => setSection(e.target.value)} className="min-h-10 rounded-full border border-line bg-white px-3 text-sm font-semibold">
              <option value="all">All sections</option>
              {r.sections.map((s) => <option key={s.key} value={s.key}>{s.name}</option>)}
            </select>
          )}
          <div role="group" aria-label="Show" className="flex flex-wrap rounded-full border border-line bg-white p-0.5 text-[13px] font-semibold">
            {(["missed", "all", "flagged", "guessed", "slow"] as Filter[]).map((f) => (
              <button key={f} type="button" aria-pressed={filter === f} onClick={() => setFilter(f)} data-testid={`filter-${f}`}
                className={`cursor-pointer rounded-full px-3 py-1.5 ${filter === f ? "bg-navy text-white" : "text-slate-600 hover:text-navy"}`}>
                {{ missed: "Missed", all: "All", flagged: "Marked", guessed: "Guessed", slow: "Slow" }[f]} ({counts[f]})
              </button>
            ))}
          </div>
        </div>
        {filter === "slow" && <p className="text-xs text-slate">Questions that took more than twice the SAT's time per question for their section.</p>}
        {shown.length === 0 && <p className="text-sm text-slate">Nothing here.</p>}
        <div className="flex flex-col gap-2">
          {shown.map((m) => <ReviewRow key={m.id} m={m} passage={m.passage ? r.passages[m.passage] : undefined} slow={slow(m)} showSection={full && section === "all"} />)}
        </div>
      </section>
    </>
  );
}

function PassageText({ passage }: { passage: SatPassage }) {
  return (
    <div className="mt-2 flex flex-col gap-2 text-sm leading-relaxed">
      {passage.paragraphs.map((p, i) => <p key={`p${i}`}>{p}</p>)}
      {passage.parts.map((part, i) => (
        <div key={`t${i}`} className="flex flex-col gap-1">
          {part.label && <p className="font-bold">{part.label}</p>}
          {part.paragraphs.map((p, j) => <p key={j}>{p}</p>)}
        </div>
      ))}
      {passage.notes.length > 0 && (
        <>
          {passage.intro && <p>{passage.intro}</p>}
          <ul className="list-disc pl-5">{passage.notes.map((n, i) => <li key={i}>{n}</li>)}</ul>
        </>
      )}
      {passage.table && <div className="overflow-x-auto"><DataTable table={passage.table} /></div>}
    </div>
  );
}

function ReviewRow({ m, passage, slow, showSection }: { m: SatReviewItem; passage?: SatPassage; slow: boolean; showSection: boolean }) {
  const status = m.correct ? "Right" : m.blank ? "Blank" : "Wrong";
  const tone = m.correct ? "text-green-700" : m.blank ? "text-slate-600" : "text-red-600";
  const Icon = m.correct ? Check : m.blank ? Minus : X;
  const yours = m.blank ? "blank" : m.spr ? m.text : m.letters[m.choice!];
  const key = m.spr ? m.spr_answers.join(" or ") : m.letters[m.answer!];
  return (
    <details className="group rounded-2xl border border-line bg-white" data-testid={`review-${m.section}-m${m.module}-q${m.num}`}>
      <summary className="flex cursor-pointer list-none flex-wrap items-center gap-x-4 gap-y-1 px-4 py-3 text-sm">
        <span className={`font-bold ${showSection ? "w-44" : "w-24"}`}>{showSection ? `${SHORT[m.section]} ` : ""}M{m.module} Q{m.num}</span>
        <span className={`flex w-20 items-center gap-1 font-semibold ${tone}`}><Icon className="size-4" aria-hidden="true" />{status}</span>
        <span className="text-slate-600">You: {yours} · Key: {key}</span>
        <span className={`tabular-nums ${slow ? "font-semibold text-amber-700" : "text-slate-600"}`}>{secs(m.time_ms)}</span>
        <span className="min-w-0 flex-1 truncate text-slate-600">{m.skill.name}</span>
        <span className="flex gap-1.5 text-xs">
          {m.flagged && <span className="rounded-full bg-amber-50 px-2 py-0.5 font-semibold text-amber-800">Marked</span>}
          {m.guessed && <span className="rounded-full bg-sky px-2 py-0.5 font-semibold text-blue-deep">Guessed</span>}
        </span>
      </summary>
      <div className="flex flex-col gap-3 border-t border-slate-100 px-4 py-4">
        {passage && (
          <details>
            <summary className="cursor-pointer text-sm font-semibold text-blue-deep">Show passage</summary>
            <PassageText passage={passage} />
          </details>
        )}
        <p className="font-medium">{withRadicals(m.stem)}</p>
        {m.table && <div className="overflow-x-auto"><DataTable table={m.table} /></div>}
        {m.spr ? (
          <p className="text-sm">
            Your answer: <strong>{m.blank ? "blank" : m.text}</strong>. Accepted: <strong>{m.spr_answers.join(", ")}</strong>.
          </p>
        ) : (
          <div className="flex flex-col gap-2">
            {m.choices.map((c, k) => (
              <AnswerChoice key={k} letter={m.letters[k]} disabled state={k === m.answer ? "correct" : k === m.choice ? "incorrect" : "default"}>
                {withRadicals(c)}
                {k === m.choice && k !== m.answer && <span className="ml-2 text-xs font-semibold text-red-600">Your answer</span>}
              </AnswerChoice>
            ))}
            {m.blank && <p className="text-[13px] font-semibold text-slate">You left this one blank.</p>}
          </div>
        )}
        {m.explanation && <p className="rounded-xl bg-sky p-3.5 text-sm"><strong>Why: </strong>{withRadicals(m.explanation)}</p>}
        {m.trap && <p className="text-sm text-slate-600">{m.trap}</p>}
        {m.skill.page && <Link to={paths.skill(m.skill.slug)} className="self-start text-sm font-semibold">Practice {m.skill.name}</Link>}
      </div>
    </details>
  );
}
