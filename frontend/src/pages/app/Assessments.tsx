import { ArrowRight } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router";
import { Ace } from "../../components/Ace";
import { AppShell } from "../../components/app/AppShell";
import { SectionTabs } from "../../components/app/SectionTabs";
import { CardSkeleton, ErrorState, useToast } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { useLoad } from "../../lib/courses";
import { fmtDate, learning } from "../../lib/learning";
import { progressApi, type AssessmentRow, type Assessments } from "../../lib/progress";
import { paths } from "../../routes";

export default function AssessmentsPage() {
  return (
    <AppShell role="student">
      <div className="flex flex-col gap-[22px]">
        <SectionTabs group="practice" />
        <div className="flex items-center gap-3.5">
          <Ace skin="student" mood="focused" intro="nod" name="page" className="size-[60px] shrink-0" />
          <div>
            <h1 className="text-[34px] font-extrabold tracking-[-0.025em]">Tests</h1>
            <p className="mt-1.5 text-slate">Diagnostics, and full-length ACT practice tests you can also take one section at a time. Scores are practice estimates, not official SAT or ACT scores.</p>
          </div>
        </div>
        <Body />
      </div>
    </AppShell>
  );
}

const STATUS: Record<AssessmentRow["status"], [string, string]> = {
  done: ["Completed", "bg-green-50 text-green-700"],
  progress: ["In progress", "bg-[#fffaf0] text-amber-700"],
  new: ["Not started", "bg-slate-100 text-slate-600"],
  soon: ["Coming soon", "bg-slate-100 text-slate-400"],
};
const TYPES = ["All", "Diagnostic", "Full-length", "Section test"] as const;

function Body() {
  const { data, error, reload } = useLoad("assessments", progressApi.assessments);
  const [type, setType] = useState<(typeof TYPES)[number]>("All");
  const navigate = useNavigate();
  const toast = useToast();
  const [busy, setBusy] = useState(false);
  useTitle("Tests");
  if (error) return <ErrorState title="Couldn't load your tests" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  const d: Assessments = data;
  const start = async (exam: string) => {
    setBusy(true);
    try {
      if (exam === "act") {
        const r = await learning.startActDiagnostic();
        if (r.review) navigate(`/app/results/${r.id}`);
        else navigate(paths.actDiagnostic);
      } else {
        const { id } = await progressApi.startDiagnostic(exam);
        navigate(`/app/assessments/${id}`);
      }
    } catch {
      toast.show({ tone: "dark", text: "Couldn't start the test. Try again." });
      setBusy(false);
    }
  };
  const rows = d.rows.filter((r) => type === "All" || r.type === type);
  const n = d.next;
  return (
    <>
      <section className="flex flex-wrap gap-3.5">
        <div className="flex min-w-0 flex-[2_1_420px] flex-col gap-3 rounded-[18px] border-2 border-blue-deep bg-white p-[22px]">
          <p className="text-xs font-bold tracking-[0.06em] text-blue-deep">UP NEXT</p>
          <h2 className="text-2xl font-extrabold">{n.title}</h2>
          <p className="text-sm leading-relaxed text-slate-600">{n.meta}</p>
          <div className="flex flex-wrap gap-2.5">
            {n.to ? <Link to={n.to} className="btn btn-primary min-h-[46px]">{n.cta}</Link>
              : <button type="button" disabled={busy} aria-busy={busy} onClick={() => n.start && start(n.start)} className="btn btn-primary min-h-[46px]">{n.cta}</button>}
          </div>
        </div>
        {d.latest ? (
          <Link to={`/app/results/${d.latest.id}`} className="flex min-w-0 flex-[1_1_260px] flex-col gap-2 rounded-[18px] bg-navy p-[22px] text-white hover:text-white">
            <span className="text-xs font-semibold text-[#93c5fd]">Latest result · {d.latest.exam} diagnostic · {fmtDate(d.latest.date, { month: "short", day: "numeric" })}</span>
            <span className="font-display text-[40px] font-extrabold tracking-[-0.02em] tabular-nums">
              {d.latest.exam === "ACT" && d.latest.score != null ? d.latest.score : `${d.latest.low}–${d.latest.high}`}
            </span>
            <span className="text-[13px] text-slate-300">
              {d.latest.exam === "ACT" && d.latest.score != null
                ? `Your Aptora score${d.latest.prev?.score != null ? ` · was ${d.latest.prev.score} last time` : ""}`
                : `Practice range${d.latest.prev ? ` · was ${d.latest.prev.low}–${d.latest.prev.high} last time` : ""}`}
            </span>
            <span className="mt-auto flex items-center gap-1.5 text-sm font-semibold text-[#93c5fd]">View full results<ArrowRight className="size-[15px]" aria-hidden="true" /></span>
          </Link>
        ) : (
          <div className="flex min-w-0 flex-[1_1_260px] flex-col justify-center gap-2 rounded-[18px] border-[1.5px] border-dashed border-slate-300 bg-white p-[22px]">
            <span className="font-display text-lg font-bold">No results yet</span>
            <span className="text-[13px] text-slate">Your score shows here after your first test.</span>
          </div>
        )}
      </section>
      <div className="flex flex-wrap gap-1.5" role="group" aria-label="Type">
        {TYPES.map((t) => (
          <button key={t} type="button" aria-pressed={type === t} onClick={() => setType(t)}
            className={`cursor-pointer rounded-full border px-3 py-[7px] text-[13px] font-semibold ${type === t ? "border-navy bg-navy text-white" : "border-line bg-white text-slate-600"}`}>{t}</button>
        ))}
      </div>
      <section className="overflow-hidden rounded-2xl border border-line bg-white">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[720px] border-collapse text-sm">
            <thead>
              <tr className="bg-canvas text-left text-xs text-slate">
                {["Test", "Type", "Length", "Status", "Result", ""].map((h, i) => <th key={i} scope="col" className="px-[18px] py-3 font-semibold">{h}</th>)}
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => {
                const [label, tone] = STATUS[r.status];
                const [date, range] = r.result.includes("|") ? r.result.split("|") : [null, r.result];
                return (
                  <tr key={r.key} className="border-t border-slate-100">
                    <td className="px-[18px] py-3.5"><span className={`block font-semibold ${r.status === "soon" ? "text-slate-400" : ""}`}>{r.name}</span><span className="text-xs text-slate">{r.exam}</span></td>
                    <td className="px-[18px] py-3.5 text-slate-600">{r.type}</td>
                    <td className="px-[18px] py-3.5 text-slate-600">{r.length || "—"}</td>
                    <td className="px-[18px] py-3.5"><span className={`rounded-md px-2 py-[3px] text-xs font-semibold ${tone}`}>{label}</span></td>
                    <td className="px-[18px] py-3.5 font-semibold">{date ? `${fmtDate(date, { month: "short", day: "numeric" })} · ${range}` : r.status === "soon" ? "" : range || "—"}</td>
                    <td className="px-[18px] py-3.5 text-right">
                      {r.to ? <Link to={r.to} className="text-[13px] font-semibold">{r.cta || (r.status === "done" ? "View results" : "Resume")}</Link>
                        : r.start ? <button type="button" disabled={busy} onClick={() => start(r.start!)} className="cursor-pointer text-[13px] font-semibold text-blue-deep">Start</button> : null}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
}
