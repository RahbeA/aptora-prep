import { ArrowLeft, Eye, Lock, SlidersHorizontal } from "lucide-react";
import { useState } from "react";
import { Link, useParams } from "react-router";
import { SEQ } from "../../components/ops/charts";
import { Badge, Empty, Failed, Loading, OpsShell, Panel, ReasonDialog } from "../../components/ops/ui";
import { useLoad } from "../../lib/courses";
import { num, ops, useAdmin, when } from "../../lib/ops";

const LEVELS = ["Not started", "Familiar", "Proficient", "Mastered"];
const LEVEL_COLORS = ["#e2e8f0", SEQ[3], SEQ[6], SEQ[8]];

export default function OpsUserDetail() {
  const { id = "" } = useParams();
  const { admin } = useAdmin();
  const [tick, setTick] = useState(0);
  const { data, error, reload } = useLoad(`ops-user:${id}:${tick}`, () => ops.user(id));
  const [revealing, setRevealing] = useState(false);
  return (
    <OpsShell title={data ? data.user.name : "User"} actions={
      <>
        <Link to="/ops/database/users" className="btn btn-secondary btn-sm"><ArrowLeft className="size-3.5" />All users</Link>
        <Link to={`/ops/control?user=${id}`} className="btn btn-secondary btn-sm"><SlidersHorizontal className="size-3.5" />Account actions</Link>
      </>}>
      {error && <Panel><Failed onRetry={reload} /></Panel>}
      {!data && !error && <Panel pad={false}><Loading rows={10} /></Panel>}
      {data && (
        <>
          <section className="flex flex-wrap items-center gap-x-6 gap-y-2 rounded-2xl border border-line bg-white p-4 text-[13px]">
            <span className="font-mono text-sm font-semibold">{data.user.email}</span>
            <Badge tone="blue">{data.profile.role ?? data.user.role}</Badge>
            {data.user.active ? <Badge tone="green">active</Badge> : <Badge tone="red">suspended</Badge>}
            {data.user.verified ? <Badge tone="green">email verified</Badge> : <Badge tone="amber">not verified</Badge>}
            <span className="text-slate">Joined {when(data.user.joined, false)}</span>
            {data.profile.grade && <span className="text-slate">Grade {data.profile.grade}</span>}
            <span className="text-slate">User #{data.user.id}</span>
          </section>

          <div className="grid grid-cols-[repeat(auto-fill,minmax(150px,1fr))] gap-3">
            {[["Study minutes", data.stats.minutes], ["Answers", data.stats.answers], ["Lessons done", data.stats.lessons], ["XP", data.study?.xp ?? 0]].map(([l, v]) => (
              <div key={l} className="rounded-2xl border border-line bg-white p-4"><p className="text-[12px] font-semibold text-slate">{l}</p><p className="font-display text-2xl font-extrabold tabular-nums">{num(Number(v))}</p></div>
            ))}
          </div>

          <div className="grid gap-3 min-[1100px]:grid-cols-3">
            <Panel title="Study profile">
              {data.study ? (
                <dl className="grid grid-cols-2 gap-y-1.5 text-[13px]">
                  <dt className="text-slate">Exam</dt><dd className="uppercase">{data.study.exam}</dd>
                  <dt className="text-slate">Test date</dt><dd>{data.study.test_date ? when(data.study.test_date + "T12:00:00", false) : "—"}</dd>
                  <dt className="text-slate">Target</dt><dd>{data.study.target ?? "—"}</dd>
                  <dt className="text-slate">Daily goal</dt><dd>{data.study.daily_minutes} min</dd>
                  <dt className="text-slate">Study days</dt><dd>{"MTWTFSS".split("").map((d, i) => <span key={i} className={data.study!.study_days[i] === "1" ? "font-bold" : "text-slate-300"}>{d}</span>)}</dd>
                  <dt className="text-slate">Onboarded</dt><dd>{data.study.onboarded ? "yes" : "no"}</dd>
                </dl>
              ) : <p className="text-[13px] text-slate">No study profile (parent account or onboarding not started).</p>}
            </Panel>
            <Panel title="Practice score history">
              {data.diagnostics.length ? (
                <ul className="flex flex-col gap-2 text-[13px]">
                  {data.diagnostics.map((d, i) => {
                    const [lo, hi] = d.exam === "act" ? [1, 36] : [400, 1600];
                    return (
                      <li key={i} className="flex flex-col gap-1">
                        <span className="flex justify-between"><span className="uppercase">{d.exam} diagnostic · {when(d.date, false)}</span><strong>{d.low}–{d.high}</strong></span>
                        <span className="relative block h-2 rounded bg-slate-100"><span className="absolute inset-y-0 rounded bg-blue-deep" style={{ left: `${((d.low - lo) / (hi - lo)) * 100}%`, width: `${Math.max(2, ((d.high - d.low) / (hi - lo)) * 100)}%` }} /></span>
                      </li>
                    );
                  })}
                </ul>
              ) : <p className="text-[13px] text-slate">No diagnostics yet.</p>}
            </Panel>
            <Panel title={<span className="flex items-center gap-1.5"><Lock className="size-3.5" />Private data</span>}>
              <p className="text-[13px] text-slate">{data.private.tutor_chats} tutor chats · {data.private.notes} lesson notes · {data.private.goals} personal goals</p>
              {data.private.revealed ? (
                <ul className="mt-2 flex max-h-[200px] flex-col gap-1.5 overflow-auto text-[13px]">
                  {data.private.items.map((it, i) => <li key={i} className="rounded-lg bg-amber-50 px-2 py-1.5"><span className="font-semibold">{it.kind}:</span> {it.text}</li>)}
                  {!data.private.items.length && <li className="text-slate">Nothing stored.</li>}
                </ul>
              ) : admin?.role === "owner" ? (
                <button type="button" onClick={() => setRevealing(true)} className="btn btn-secondary btn-sm mt-2"><Eye className="size-3.5" />Reveal for 15 minutes</button>
              ) : <p className="mt-2 text-[12px] font-semibold text-slate">Only owners can reveal private data.</p>}
            </Panel>
          </div>

          <Panel title="Mastery by course">
            {data.mastery.length ? (
              <div className="flex flex-col gap-2.5">
                {data.mastery.map((m) => {
                  const total = m.levels.reduce((a, b) => a + b, 0) || 1;
                  return (
                    <div key={m.course} className="grid grid-cols-[180px_1fr_auto] items-center gap-3 text-[13px] max-[600px]:grid-cols-1">
                      <span className="font-semibold">{m.course}</span>
                      <span className="flex h-4 gap-[2px] overflow-hidden rounded">
                        {m.levels.map((n, i) => n > 0 && <span key={i} title={`${LEVELS[i]}: ${n}`} style={{ width: `${(n / total) * 100}%`, background: LEVEL_COLORS[i] }} />)}
                      </span>
                      <span className="text-[12px] text-slate tabular-nums">{m.levels[3]} mastered · {m.levels[1] + m.levels[2]} in progress of {m.total}</span>
                    </div>
                  );
                })}
                <p className="flex flex-wrap gap-3 text-[11px] text-slate">{LEVELS.map((l, i) => <span key={l} className="flex items-center gap-1"><span className="size-2.5 rounded-sm" style={{ background: LEVEL_COLORS[i] }} />{l}</span>)}</p>
              </div>
            ) : <p className="text-[13px] text-slate">No mastery data.</p>}
          </Panel>

          <div className="grid gap-3 min-[1100px]:grid-cols-2">
            <Panel title="Recent activity" pad={false}>
              {data.activity.length ? data.activity.map((a, i) => (
                <div key={i} className="flex gap-3 border-b border-slate-100 px-4 py-2 text-[13px] last:border-0"><span className="w-[72px] shrink-0 text-slate">{a.when}</span>{a.text}</div>
              )) : <Empty title="No activity" body="Nothing in the last three weeks." />}
            </Panel>
            <div className="flex flex-col gap-3">
              <Panel title="Parent connections">
                {data.links.length ? data.links.map((l) => <p key={l.id} className="text-[13px]">{l.parent} → {l.student} <Badge tone="green">{l.status}</Badge></p>)
                  : <p className="text-[13px] text-slate">None.</p>}
              </Panel>
              <Panel title="Notifications" pad={false}>
                {data.notifications.length ? data.notifications.map((n, i) => (
                  <p key={i} className="flex justify-between gap-3 border-b border-slate-100 px-4 py-1.5 text-[13px] last:border-0"><span className={n.read ? "text-slate" : "font-semibold"}>{n.title}</span><span className="shrink-0 text-[12px] text-slate">{when(n.at)}</span></p>
                )) : <p className="p-4 text-[13px] text-slate">None.</p>}
              </Panel>
            </div>
          </div>

          <Panel title="Audit entries about this user" pad={false} actions={<Link to={`/ops/audit?target_type=user&target_id=${id}`} className="text-[13px] font-semibold">Open in audit log</Link>}>
            {data.audit.length ? data.audit.map((e) => (
              <div key={e.id} className="flex flex-wrap gap-x-3 border-b border-slate-100 px-4 py-2 text-[13px] last:border-0">
                <span className="w-[120px] shrink-0 text-slate">{when(e.at)}</span><code className="font-semibold">{e.action}</code><span className="text-slate">{e.actor}</span>{e.reason && <span className="italic text-slate-600">“{e.reason}”</span>}
              </div>
            )) : <p className="p-4 text-[13px] text-slate">No admin actions on this account.</p>}
          </Panel>

          <ReasonDialog open={revealing} title={`Reveal ${data.user.name}'s private data`} cta="Reveal for 15 minutes" onClose={() => setRevealing(false)}
            changes={<>Shows tutor chats, lesson notes and personal goals for this user for 15 minutes. Logged with your reason.</>}
            onConfirm={async (reason) => {
              await ops.reveal("user", data.user.id, reason);
              setTick(tick + 1);
            }} />
        </>
      )}
    </OpsShell>
  );
}
