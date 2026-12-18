import { ArrowLeft } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router";
import { AppShell } from "../../components/app/AppShell";
import { SectionTabs } from "../../components/app/SectionTabs";
import { CardSkeleton, ErrorState, useToast } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { useLoad } from "../../lib/courses";
import { learning, type ActTestForm, type ActTestResults, type ActTestSectionKey } from "../../lib/learning";
import { paths } from "../../routes";

const SECTION_NAME: Record<string, string> = { english: "English", math: "Math", reading: "Reading", science: "Science" };
const hm = (min: number) => (min >= 60 ? `${Math.floor(min / 60)} hr ${min % 60} min` : `${min} min`);

/** The ACT practice forms: start or resume a full-length test or one section. */
export default function ActTestsPage() {
  return (
    <AppShell role="student">
      <div className="flex flex-col gap-[22px]">
        <SectionTabs group="practice" />
        <div>
          <Link to={paths.assessments} className="inline-flex items-center gap-1.5 text-sm font-semibold"><ArrowLeft className="size-4" aria-hidden="true" />All tests</Link>
          <h1 className="mt-2 text-[34px] font-extrabold tracking-[-0.025em]">ACT practice tests</h1>
          <p className="mt-1.5 max-w-[640px] text-slate">
            Each test has English, Math and Reading, timed like the real ACT. Your answers save as you go, and the clock keeps running if you close the tab. Scores are practice estimates, not official ACT scores.
          </p>
        </div>
        <Catalog />
      </div>
    </AppShell>
  );
}

function Catalog() {
  const { data, error, reload } = useLoad("act-tests", learning.actTests);
  const navigate = useNavigate();
  const toast = useToast();
  const [busy, setBusy] = useState("");
  useTitle("ACT practice tests");
  if (error) return <ErrorState title="Couldn't load the practice tests" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  const start = async (form: string, section?: ActTestSectionKey) => {
    setBusy(`${form}:${section || "full"}`);
    try {
      const { id } = await learning.actTestStart(form, section);
      navigate(paths.actTest(id));
    } catch {
      toast.show({ tone: "dark", text: "Couldn't start the test. Try again." });
      setBusy("");
    }
  };
  if (!data.forms.length) return <p className="text-slate">No practice tests are available yet.</p>;
  return (
    <section className="grid gap-3.5 [grid-template-columns:repeat(auto-fill,minmax(300px,1fr))]">
      {data.forms.map((f) => <FormCard key={f.code} form={f} busy={busy} onStart={start} />)}
    </section>
  );
}

function FormCard({ form, busy, onStart }: { form: ActTestForm; busy: string; onStart: (form: string, section?: ActTestSectionKey) => void }) {
  const scored = form.sections.filter((s) => s.key !== "science");
  const minutes = scored.reduce((n, s) => n + s.minutes, 0);
  const questions = scored.reduce((n, s) => n + s.questions, 0);
  const openFull = form.open.find((o) => o.kind === "full_length");
  const best = form.done.filter((d) => d.composite != null).sort((a, b) => (b.date || "").localeCompare(a.date || ""))[0];
  return (
    <article className="flex flex-col gap-3 rounded-[18px] border border-line bg-white p-5" data-testid={`act-form-${form.code}`}>
      <div className="flex items-baseline justify-between gap-2">
        <h2 className="text-xl font-extrabold">Practice test {form.code}</h2>
        {best && <Link to={paths.actTestResults(best.id)} className="text-[13px] font-semibold">Last score {best.composite}</Link>}
      </div>
      <p className="text-sm text-slate">{hm(minutes)} · {questions} questions</p>
      {openFull ? (
        <Link to={paths.actTest(openFull.id)} className="btn btn-primary min-h-11">Resume full test</Link>
      ) : (
        <button type="button" disabled={!!busy} aria-busy={busy === `${form.code}:full`} onClick={() => onStart(form.code)} className="btn btn-primary min-h-11">
          {busy === `${form.code}:full` ? "Starting…" : "Start full test"}
        </button>
      )}
      <div className="flex flex-wrap gap-2" role="group" aria-label={`Section tests on ${form.code}`}>
        {scored.map((s) => {
          const open = form.open.find((o) => o.kind === "section" && o.section === s.slug);
          return open ? (
            <Link key={s.key} to={paths.actTest(open.id)} className="btn btn-secondary btn-sm">Resume {s.name.replace(/^ACT /, "")}</Link>
          ) : (
            <button key={s.key} type="button" disabled={!!busy} onClick={() => onStart(form.code, s.key)} className="btn btn-secondary btn-sm"
              aria-label={`Start the ${SECTION_NAME[s.key]} section test, ${s.minutes} minutes`}>
              {SECTION_NAME[s.key]} · {s.minutes} min
            </button>
          );
        })}
      </div>
    </article>
  );
}

/** Scores for one finished sitting. */
export function ActTestResultsPage() {
  const { id = "" } = useParams();
  const { data, error, reload } = useLoad(`act-test-results-${id}`, () => learning.actTestResults(id));
  useTitle("Practice test results");
  return (
    <AppShell role="student">
      <div className="flex flex-col gap-[22px]">
        <Link to={paths.actTests} className="inline-flex items-center gap-1.5 text-sm font-semibold"><ArrowLeft className="size-4" aria-hidden="true" />ACT practice tests</Link>
        {error ? <ErrorState title="Couldn't load these results" onRetry={reload} /> : !data ? <CardSkeleton /> : <Results r={data} />}
      </div>
    </AppShell>
  );
}

function Results({ r }: { r: ActTestResults }) {
  const full = r.kind === "full_length";
  const estimated = r.sections.some((s) => s.estimated);
  const headline = full ? r.composite : r.sections[0]?.scale;
  return (
    <>
      <section className="flex flex-col gap-2 rounded-[18px] bg-navy p-[22px] text-white" data-testid="act-test-score">
        <span className="text-xs font-semibold text-[#93c5fd]">
          Practice test {r.form} · {full ? "Full-length" : `${SECTION_NAME[r.sections[0]?.key] || ""} section`}
          {r.submitted_at ? ` · ${new Date(r.submitted_at).toLocaleDateString("en-US", { month: "short", day: "numeric" })}` : ""}
        </span>
        <span className="font-display text-[48px] font-extrabold tabular-nums">{headline ?? "—"}</span>
        <span className="text-[13px] text-slate-300">
          {full ? "Composite: the average of your English, Math and Reading scores, rounded." : "Section score, 1 to 36."} Practice estimate, not an official ACT score.
        </span>
      </section>
      <section className="overflow-hidden rounded-2xl border border-line bg-white">
        <table className="w-full border-collapse text-sm">
          <thead>
            <tr className="bg-canvas text-left text-xs text-slate">
              {["Section", "Correct", "Score", "Time used"].map((h) => <th key={h} scope="col" className="px-[18px] py-3 font-semibold">{h}</th>)}
            </tr>
          </thead>
          <tbody>
            {r.sections.map((s) => (
              <tr key={s.key} className="border-t border-slate-100">
                <td className="px-[18px] py-3.5 font-semibold">{SECTION_NAME[s.key] || s.name}{r.timed_out.includes(`act-${s.key}`) && <span className="ml-2 text-xs font-normal text-amber-700">time ran out</span>}</td>
                <td className="px-[18px] py-3.5 tabular-nums">{s.raw} of {s.max_raw}</td>
                <td className="px-[18px] py-3.5 font-semibold tabular-nums">{s.scale}</td>
                <td className="px-[18px] py-3.5 tabular-nums text-slate-600">{s.seconds != null ? `${Math.round(s.seconds / 60)} min` : "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      {estimated && <p className="text-xs text-slate">The raw-to-scale conversions for this practice form are our estimates.</p>}
    </>
  );
}
