import {
  Award, Calendar, Check, CircleAlert, CircleCheck, Clock, Compass, MessageCircle, Minus, PartyPopper, Star, Trophy, type LucideIcon,
} from "lucide-react";
import { Link } from "react-router";
import { Ace } from "../../components/Ace";
import { AppShell } from "../../components/app/AppShell";
import { CardSkeleton, ErrorState } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { NoStudent, NotShared, PrivacyNote, StudentSwitcher, useStudents } from "../../components/parent/common";
import { useAuth } from "../../lib/auth";
import { useLoad } from "../../lib/courses";
import { familyApi, shortDate, type Link as FamilyLink, type Overview } from "../../lib/family";
import { paths } from "../../routes";

const TIP_ICONS: Record<string, [LucideIcon, string, string]> = {
  "party-popper": [PartyPopper, "#fff7ea", "#ea8a0c"], "message-circle": [MessageCircle, "#eef4ff", "#2563eb"],
  calendar: [Calendar, "#f0fdf4", "#16a34a"], compass: [Compass, "#fffaf0", "#d97706"],
};
const WIN_ICONS: Record<string, [LucideIcon, string]> = { award: [Award, "#2563eb"], trophy: [Trophy, "#f59e0b"], star: [Star, "#101c38"] };

export const longDate = (iso: string) => {
  const d = new Date(`${iso}T12:00:00`);
  return d.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" });
};

export default function ParentDashboard() {
  useTitle("Overview");
  return (
    <AppShell role="parent">
      <Body />
    </AppShell>
  );
}

function Body() {
  const { user } = useAuth();
  const s = useStudents();
  if (s.error) return <ErrorState title="Couldn't load your students" onRetry={s.reload} />;
  if (!s.loaded) return <CardSkeleton />;
  const pending = s.links.filter((l) => l.status === "pending" || l.status === "expired");
  return (
    <div className="mx-auto flex w-full max-w-[860px] flex-col gap-5">
      {!s.current ? (
        <>
          <h1 className="text-[clamp(28px,3.6vw,38px)] font-extrabold tracking-[-0.025em]">Hi {user?.first_name}</h1>
          {pending.length ? <Waiting links={pending} /> : <NoStudent />}
        </>
      ) : (
        <Student key={s.current.id} link={s.current} parentName={user?.first_name ?? ""} switcher={<StudentSwitcher links={s.links} current={s.current} pick={s.pick} />} />
      )}
    </div>
  );
}

function Waiting({ links }: { links: FamilyLink[] }) {
  return (
    <div className="flex flex-col gap-3">
      {links.map((l) => (
        <section key={l.id} className="flex flex-wrap items-center gap-5 rounded-3xl border border-line bg-white p-6">
          <Ace mood="curious" className="size-20 shrink-0" />
          <div className="flex min-w-0 flex-[1_1_300px] flex-col gap-1.5">
            <p className="font-display text-xl font-bold">{l.status === "expired" ? `The invite to ${l.name} expired` : `Waiting for ${l.name} to accept`}</p>
            <p className="text-sm text-slate">Sent to {l.email} on {shortDate(l.sent)}. {l.status === "expired" ? "Resend it from Settings." : `It expires ${shortDate(l.expires)}. Nothing is shared until ${l.name} accepts.`}</p>
          </div>
          <Link to={`${paths.parentSettings}#students`} className="btn btn-secondary btn-sm">Manage invite</Link>
        </section>
      ))}
    </div>
  );
}

function Student({ link, parentName, switcher }: { link: FamilyLink; parentName: string; switcher: React.ReactNode }) {
  const { data, error, reload } = useLoad(`overview:${link.id}`, () => familyApi.overview(link.id));
  if (error) return <ErrorState title="Couldn't load this week" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  const name = data.student.name;
  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-3.5">
        <div className="flex flex-col gap-1">
          <p className="text-sm text-slate">Week of {data.week.label}</p>
          <h1 className="text-[clamp(28px,3.6vw,38px)] font-extrabold tracking-[-0.025em]">Hi {parentName}, here's {name}'s week</h1>
        </div>
        {switcher}
      </div>

      <section className="flex flex-wrap items-center gap-[22px] rounded-3xl border border-line bg-white p-[clamp(20px,3vw,28px)]">
        <Ace mood="happy" intro="wave" name="parent" className="size-24 shrink-0" />
        <div className="flex min-w-0 flex-[1_1_320px] flex-col gap-2">
          {data.status && <StatusPill status={data.status} />}
          <p className="font-display text-[clamp(20px,2.4vw,25px)] font-bold leading-[1.3]">{data.headline}</p>
          {data.test && (data.test.date ? <p className="text-sm text-slate">{data.test.exam_label} test day: {longDate(data.test.date)} · {data.test.days} day{data.test.days === 1 ? "" : "s"} away</p>
            : data.test.label ? <p className="text-sm text-slate" data-testid="parent-preset">Test: {data.test.label}</p> : null)}
        </div>
      </section>

      <div className="grid grid-cols-[repeat(auto-fit,minmax(min(100%,250px),1fr))] gap-3.5">
        <TimeCard data={data} />
        <ScoreCard data={data} />
        <HelpCard data={data} />
      </div>

      {data.tips.length > 0 && (
        <section className="flex flex-col gap-3 rounded-[20px] bg-[#eef4ff] p-5">
          <h2 className="text-lg font-bold">How you can help this week</h2>
          <div className="grid grid-cols-[repeat(auto-fit,minmax(min(100%,260px),1fr))] gap-2.5">
            {data.tips.map((t) => {
              const [Icon, bg, ink] = TIP_ICONS[t.icon] ?? TIP_ICONS["message-circle"];
              return (
                <div key={t.title} className="flex items-start gap-3 rounded-2xl bg-white p-4">
                  <span className="grid size-9 shrink-0 place-items-center rounded-xl" style={{ background: bg, color: ink }}><Icon className="size-[18px]" aria-hidden="true" /></span>
                  <span className="text-sm leading-normal"><strong>{t.title}</strong> {t.text}</span>
                </div>
              );
            })}
          </div>
        </section>
      )}

      <section className="flex flex-col gap-3 rounded-[20px] border border-line bg-white p-5">
        <div className="flex flex-wrap items-baseline justify-between gap-2.5">
          <h2 className="text-lg font-bold">Wins this week</h2>
          <Link to={`${paths.parentStudents}?s=${link.id}`} className="text-sm font-semibold">See {name}'s full progress</Link>
        </div>
        {!data.share.progress ? <NotShared what="course and skill progress" name={name} />
          : data.wins?.length ? (
            <div className="flex flex-wrap gap-2">
              {data.wins.map((w) => {
                const [Icon, bg] = WIN_ICONS[w.icon] ?? WIN_ICONS.award;
                return (
                  <span key={w.text} className="inline-flex items-center gap-2 rounded-full border border-line bg-slate-50 py-2 pl-2 pr-3.5 text-sm">
                    <span className="grid size-7 place-items-center rounded-full text-white" style={{ background: bg }}><Icon className="size-3.5" aria-hidden="true" /></span>{w.text}
                  </span>
                );
              })}
            </div>
          ) : <p className="text-sm text-slate">No new badges or mastered skills yet this week.</p>}
      </section>

      <PrivacyNote name={name} shared={data.shared} />
    </>
  );
}

function StatusPill({ status }: { status: NonNullable<Overview["status"]> }) {
  const cls = status.tone === "good" ? "bg-green-50 text-green-700" : status.tone === "warn" ? "bg-[#fffaf0] text-amber-700" : "bg-sky text-blue-deep";
  const Icon = status.tone === "good" ? CircleCheck : status.tone === "warn" ? CircleAlert : Clock;
  return <span className={`inline-flex items-center gap-1.5 self-start rounded-full px-3 py-[5px] text-[13px] font-bold ${cls}`}><Icon className="size-[15px]" aria-hidden="true" />{status.text}</span>;
}

function Panel({ q, children }: { q: string; children: React.ReactNode }) {
  return (
    <section className="flex flex-col gap-3 rounded-[20px] border border-line bg-white p-5">
      <h2 className="font-sans text-sm font-semibold text-slate">{q}</h2>
      {children}
    </section>
  );
}

function TimeCard({ data }: { data: Overview }) {
  const name = data.student.name;
  const t = data.time;
  if (!t) return <Panel q={`Is ${name} studying enough?`}><NotShared what="study time" name={name} /></Panel>;
  const enough = t.seconds / 60 >= t.goal_minutes;
  return (
    <Panel q={`Is ${name} studying enough?`}>
      <p className="font-display text-[22px] font-extrabold leading-[1.2]">{t.seconds ? `${t.label} so far this week` : "No study time yet this week"}</p>
      <div className="grid grid-cols-7 gap-1.5 text-center text-[11px] text-slate">
        {t.days.map((d) => {
          const future = d.minutes === null;
          const did = !!d.minutes;
          return (
            <span key={d.date} className="flex flex-col items-center gap-[5px]">
              <span title={future ? "Coming up" : did ? `${d.minutes} minutes` : "No study"}
                className={`grid size-7 place-items-center rounded-full ${did ? "bg-green-600 text-white" : future ? "border border-dashed border-slate-300 text-slate-300" : "bg-slate-100 text-slate-400"} ${d.today ? "ring-2 ring-blue/40 ring-offset-1" : ""}`}>
                {did ? <Check className="size-3.5" strokeWidth={3} aria-hidden="true" /> : <Minus className="size-3.5" strokeWidth={3} aria-hidden="true" />}
              </span>
              <span className={d.today ? "font-bold text-navy" : ""}>{d.l}</span>
            </span>
          );
        })}
      </div>
      <p className="text-[13px] leading-normal text-slate">
        The weekly goal is {t.goal_label} ({t.daily_minutes} min on each planned day).{enough ? " Already reached." : ""} Missing a day now and then is normal.
      </p>
    </Panel>
  );
}

function ScoreCard({ data }: { data: Overview }) {
  const name = data.student.name;
  const sc = data.score;
  if (sc === undefined) return <Panel q="Is it working?"><NotShared what="practice test results" name={name} /></Panel>;
  if (sc === null) {
    return (
      <Panel q="Is it working?">
        <p className="font-display text-[22px] font-extrabold leading-[1.2]">No practice test yet</p>
        <p className="text-[13px] leading-normal text-slate">After {name} takes the diagnostic, the Aptora score shows up here.</p>
      </Panel>
    );
  }
  const [lo, hi] = sc.scale;
  const pos = (v: number) => `${Math.max(0, Math.min(100, ((v - lo) / (hi - lo)) * 100))}%`;
  const n = sc.latest.score ?? sc.latest.mid;
  const gain = n - (sc.first.score ?? sc.first.mid);
  const act = sc.exam === "act" || sc.exam_label === "ACT";
  const head = sc.count < 2
    ? (act ? `Aptora score ${n}` : `Practice range ${sc.latest.low}–${sc.latest.high}`)
    : gain > 0 ? `Up ${gain} points since ${shortDate(sc.first.date)}` : gain < 0 ? `Down ${-gain} points since ${shortDate(sc.first.date)}` : `Same score as ${shortDate(sc.first.date)}`;
  return (
    <Panel q="Is it working?">
      <p className="font-display text-[22px] font-extrabold leading-[1.2]">{head}</p>
      <div className="flex flex-col gap-1.5">
        <div className="relative h-2.5 rounded-full bg-slate-100" aria-hidden="true">
          <div className="absolute inset-y-0 left-0 rounded-full bg-blue-deep" style={{ width: pos(sc.latest.mid) }} />
          {sc.goal && <span className="absolute top-1/2 -ml-[9px] -mt-[9px] size-[18px] rounded-full border-[3px] border-white bg-amber-500" style={{ left: pos(sc.goal) }} />}
        </div>
        <div className="flex justify-between gap-2 text-xs text-slate">
          {sc.count > 1 && <span>Started at {sc.first.mid}</span>}
          <span className="font-bold text-navy">Now {sc.latest.mid}</span>
          {sc.goal && <span>Goal {sc.goal}</span>}
        </div>
      </div>
      <p className="text-[13px] leading-normal text-slate">
        {sc.count < 2 ? "One diagnostic so far. A retake after a few weeks of study shows the change. " : ""}
        {sc.exam_label} practice estimates out of {hi}, not official scores.
      </p>
    </Panel>
  );
}

function HelpCard({ data }: { data: Overview }) {
  const name = data.student.name;
  if (!data.attention) return <Panel q={`Where does ${name} need help?`}><NotShared what="areas needing attention" name={name} /></Panel>;
  return (
    <Panel q={`Where does ${name} need help?`}>
      {data.attention.length ? (
        <>
          <p className="font-display text-[22px] font-extrabold leading-[1.2]">{data.attention[0].name}{data.attention.length > 1 ? " first" : ""}</p>
          <div className="flex flex-col gap-2 text-sm">
            {data.attention.map((a) => (
              <span key={a.name} className="flex items-start gap-2"><CircleAlert className="mt-0.5 size-[15px] shrink-0 text-amber-600" aria-hidden="true" /><span><strong className="font-semibold">{a.name}</strong> ({a.course}): {a.pct}% correct on medium and hard questions</span></span>
            ))}
          </div>
          <p className="text-[13px] font-semibold leading-normal text-green-700">Aptora's recommended practice starts with these.</p>
        </>
      ) : (
        <>
          <p className="font-display text-[22px] font-extrabold leading-[1.2]">Nothing stands out yet</p>
          <p className="text-[13px] leading-normal text-slate">A unit shows up here once {name} has answered at least 3 medium or hard questions in it and gets fewer than 70% right.</p>
        </>
      )}
    </Panel>
  );
}
