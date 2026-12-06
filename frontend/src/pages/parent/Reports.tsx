import { Printer } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router";
import { AppShell } from "../../components/app/AppShell";
import { CardSkeleton, ErrorState } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { NoStudent, NotShared, PrivacyNote, StudentSwitcher, useStudents } from "../../components/parent/common";
import { usePrefs } from "../../lib/account";
import { useAuth } from "../../lib/auth";
import { useLoad } from "../../lib/courses";
import { familyApi, type Link as FamilyLink } from "../../lib/family";
import { paths } from "../../routes";

const LEVEL = ["#f1f5f9", "#bfd6fd", "#3478f6", "#101c38"];

export default function ParentReports() {
  useTitle("Reports");
  return (
    <AppShell role="parent">
      <Body />
    </AppShell>
  );
}

function Body() {
  const s = useStudents();
  const { user } = useAuth();
  const prefs = usePrefs();
  const when = [prefs.n_weekly && "every Sunday", prefs.n_monthly && "on the 1st of each month"].filter(Boolean).join(" and ");
  if (s.error) return <ErrorState title="Couldn't load your students" onRetry={s.reload} />;
  if (!s.loaded) return <CardSkeleton />;
  return (
    <div className="flex max-w-[1200px] flex-col gap-5">
      <div className="no-print flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-[34px] font-extrabold tracking-[-0.025em]">Progress reports</h1>
          <p className="mt-1.5 text-slate">
            {when ? `Emailed to ${user?.email} ${when}.` : "Report emails are off."}{" "}
            <Link to={`${paths.parentSettings}#notifications`} className="font-semibold">Change</Link>
          </p>
        </div>
        {s.current && <StudentSwitcher links={s.links} current={s.current} pick={s.pick} />}
      </div>
      {s.current ? <Reports key={s.current.id} link={s.current} /> : <NoStudent />}
    </div>
  );
}

function Reports({ link }: { link: FamilyLink }) {
  const [kind, setKind] = useState<"weekly" | "monthly">("weekly");
  const [key, setKey] = useState<string | undefined>();
  const { data, error, reload } = useLoad(`report:${link.id}:${kind}:${key ?? ""}`, () => familyApi.report(link.id, kind, key));
  if (error) return <ErrorState title="Couldn't load the report" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  const r = data.report;
  const name = link.student?.name ?? link.name;
  const word = kind === "weekly" ? "WEEKLY" : "MONTHLY";

  return (
    <div className="flex flex-wrap items-start gap-4">
      <nav aria-label="Reports" className="no-print flex flex-[0_1_240px] flex-col gap-1.5 max-[700px]:flex-auto">
        <div className="mb-1.5 flex self-start rounded-[10px] border border-line bg-white p-1" role="group" aria-label="Report type">
          {(["weekly", "monthly"] as const).map((k) => (
            <button key={k} type="button" aria-pressed={kind === k} onClick={() => { setKind(k); setKey(undefined); }}
              className={`cursor-pointer rounded-[7px] px-3.5 py-[7px] text-[13px] font-semibold capitalize ${kind === k ? "bg-navy text-white" : "text-slate"}`}>{k}</button>
          ))}
        </div>
        <div className="flex flex-col gap-1.5 max-[700px]:flex-row max-[700px]:overflow-x-auto max-[700px]:pb-1">
          {data.list.map((p) => {
            const on = p.key === r?.key;
            return (
              <button key={p.key} type="button" aria-current={on ? "true" : undefined} onClick={() => setKey(p.key)}
                className={`flex shrink-0 cursor-pointer flex-col gap-0.5 rounded-xl border px-3.5 py-3 text-left text-navy ${on ? "border-blue-deep bg-[#f0f6ff]" : "border-line bg-white"}`}>
                <span className="text-sm font-bold">{p.title}</span><span className="text-xs text-slate">{p.sub}</span>
              </button>
            );
          })}
        </div>
      </nav>

      {r ? (
        <article className="min-w-0 flex-[1_1_520px] overflow-hidden rounded-[18px] border border-line bg-white">
          <header className="flex flex-wrap items-center justify-between gap-3.5 border-b border-line p-6">
            <div>
              <p className="text-xs font-bold tracking-[0.07em] text-blue-deep">{word} REPORT · {name.toUpperCase()}{r.in_progress ? " · IN PROGRESS" : ""}</p>
              <h2 className="mt-1.5 text-[26px] font-extrabold">{r.title}</h2>
            </div>
            <button type="button" onClick={() => window.print()} className="no-print btn btn-secondary btn-sm"><Printer className="size-[15px]" aria-hidden="true" />Print or save PDF</button>
          </header>
          <div className="flex flex-col gap-[22px] p-6">
            {r.stats.length > 0 && (
              <div className="grid grid-cols-[repeat(auto-fit,minmax(140px,1fr))] gap-2.5">
                {r.stats.map((s) => (
                  <div key={s.k} className="rounded-xl bg-slate-50 p-3.5">
                    <p className="text-xs text-slate">{s.k}</p>
                    <p className="mt-1 font-display text-[22px] font-extrabold">{s.v}</p>
                    {s.d && <p className={`mt-0.5 text-xs font-semibold ${s.d.tone === "up" ? "text-green-600" : s.d.tone === "down" ? "text-red-600" : "text-slate"}`}>{s.d.text}</p>}
                  </div>
                ))}
              </div>
            )}
            <section className="flex flex-col gap-2"><h3 className="text-[17px] font-bold">Summary</h3><p className="leading-[1.7] text-slate-700">{r.summary}</p></section>
            <section className="flex flex-col gap-2.5">
              <h3 className="text-[17px] font-bold">Subject performance</h3>
              {r.subjects.length ? r.subjects.map((s) => (
                <div key={s.n} className="flex items-center gap-3 text-sm">
                  <span className="min-w-0 flex-1">{s.n}</span>
                  <span className="h-[7px] w-[120px] shrink-0 rounded-[5px] bg-slate-100" aria-hidden="true">
                    <span className="block h-full rounded-[5px]" style={{ width: `${s.v}%`, background: s.v >= 75 ? "#101c38" : s.v >= 55 ? "#3478f6" : "#f87171" }} />
                  </span>
                  <span className="w-10 text-right font-bold">{s.v}%</span>
                </div>
              )) : <NotShared what="course and skill progress" name={name} />}
            </section>
            <section className="flex flex-col gap-2">
              <h3 className="text-[17px] font-bold">Study consistency</h3>
              {r.days ? (
                <>
                  <div className="grid grid-cols-7 gap-1.5">
                    {r.days.map((d, i) => (
                      <span key={i} className="flex flex-col items-center gap-1 text-[11px] text-slate">
                        <span title={d.level === null ? "Coming up" : `${d.minutes} min${kind === "monthly" ? " on average" : ""}`}
                          className={`h-[34px] w-full rounded-lg ${d.level === null ? "border border-dashed border-slate-200" : ""}`}
                          style={d.level === null ? undefined : { background: LEVEL[d.level] }} />
                        {d.l}
                      </span>
                    ))}
                  </div>
                  <p className="text-xs text-slate">{kind === "monthly" ? "Average minutes per weekday this month. " : ""}Darker means closer to the daily goal; the darkest means it was met.</p>
                </>
              ) : <NotShared what="study time" name={name} />}
            </section>
            {r.improve && (
              <section className="flex flex-col gap-2 rounded-[14px] border border-[#fde7c2] bg-[#fffaf0] p-4">
                <h3 className="text-[17px] font-bold">Areas for improvement</h3>
                <p className="leading-[1.65] text-slate-700">{r.improve}</p>
              </section>
            )}
            <PrivacyNote name={name} shared={data.shared} />
          </div>
        </article>
      ) : (
        <p className="text-slate">No reports yet.</p>
      )}
    </div>
  );
}
