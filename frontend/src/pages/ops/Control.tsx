import { Activity, AlertTriangle, CheckCircle2, Database as DbIcon, Mail, Play, Plus, Search, Trash2, XCircle } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { Link, useSearchParams } from "react-router";
import { Badge, Failed, field, inputCls, Loading, OpsShell, Panel, ReasonDialog, Toggle } from "../../components/ops/ui";
import { useToast } from "../../components/ds/feedback";
import { useLoad } from "../../lib/courses";
import { ago, num, ops, useAdmin, when, type ControlData, type Flag, type UserCard } from "../../lib/ops";

type Pending = { title: string; changes: ReactNode; cta: string; danger?: boolean; confirm?: string; run: (reason: string, typed: string) => Promise<unknown> };

export default function OpsControl() {
  const [pending, setPending] = useState<Pending | null>(null);
  return (
    <OpsShell title="Control">
      <p className="-mt-2 text-[13px] text-slate">Every change here asks for a reason and goes into the audit log.</p>
      <Platform ask={setPending} />
      <div className="grid gap-3 min-[1100px]:grid-cols-2">
        <Users ask={setPending} />
        <Jobs ask={setPending} />
      </div>
      <Health />
      <ReasonDialog open={!!pending} title={pending?.title ?? ""} cta={pending?.cta ?? "Confirm"} danger={pending?.danger} confirmText={pending?.confirm}
        changes={pending?.changes} onClose={() => setPending(null)} onConfirm={(r, t) => pending!.run(r, t)} />
    </OpsShell>
  );
}

const SWITCHES: [keyof ControlData["config"], string, string][] = [
  ["maintenance", "Maintenance mode", "Students and parents see the maintenance page; the API returns 503. This console keeps working."],
  ["signups_open", "New sign-ups", "When off, the sign-up form says sign-ups are paused."],
  ["invites_open", "Parent invites", "When off, parents can't send new invites."],
  ["tutor_enabled", "AI tutor", "When off, Ask Ace chat says it's unavailable (hints and stored explanations still work)."],
  ["email_enabled", "Email sending", "When off, no email goes out at all: verification codes, resets, reports and admin alerts."],
];

function Platform({ ask }: { ask: (p: Pending) => void }) {
  const toast = useToast();
  const { data, error, reload } = useLoad("ops-control", ops.control);
  const [state, setState] = useState<ControlData | null>(null);
  const d = state ?? data;
  const [msg, setMsg] = useState({ maintenance_message: "", maintenance_until: "" });
  const [banner, setBanner] = useState({ banner_text: "", banner_audience: "all", banner_tone: "info", banner_start: "", banner_end: "" });
  const [test, setTest] = useState<{ ok: boolean; message: string } | null>(null);
  useEffect(() => {
    if (!d) return;
    setMsg({ maintenance_message: d.config.maintenance_message, maintenance_until: d.config.maintenance_until });
    setBanner({ banner_text: d.config.banner_text, banner_audience: d.config.banner_audience, banner_tone: d.config.banner_tone,
      banner_start: d.config.banner_start?.slice(0, 16) ?? "", banner_end: d.config.banner_end?.slice(0, 16) ?? "" });
  }, [d]);
  if (error) return <Panel><Failed onRetry={reload} /></Panel>;
  if (!d) return <Panel pad={false}><Loading rows={6} /></Panel>;
  const c = d.config;
  const save = (title: string, body: Record<string, unknown>, changes: ReactNode, danger = false) => ask({
    title, changes, cta: "Apply", danger,
    run: async (reason) => {
      setState(await ops.setControl({ ...body, reason }));
      toast.show({ tone: "dark", text: "Saved" });
    },
  });
  const local = (iso: string) => (iso ? new Date(iso).toISOString() : null);

  return (
    <>
      <div className="grid gap-3 min-[1100px]:grid-cols-[1.2fr_1fr]">
        <Panel title="Platform switches" pad={false}>
          {SWITCHES.map(([k, label, desc]) => {
            const on = c[k] as boolean;
            const danger = (k === "maintenance" && !on) || (k !== "maintenance" && on);
            return (
              <div key={k} className="flex items-start gap-3 border-b border-slate-100 px-4 py-3 last:border-0">
                <span className="min-w-0 flex-1">
                  <span className="flex items-center gap-2 text-[13px] font-semibold">{label}
                    {k === "maintenance" ? (on && <Badge tone="red">on</Badge>) : (!on && <Badge tone="amber">off</Badge>)}
                    {k === "maintenance" && c.env_maintenance && <Badge tone="red">forced by MAINTENANCE_MODE env</Badge>}
                  </span>
                  <span className="text-[12px] text-slate">{desc}</span>
                  {k === "tutor_enabled" && (
                    <span className="mt-1 flex flex-wrap items-center gap-2 text-[12px]">
                      Provider: <strong>{c.provider || "none"}</strong> {c.provider_ready ? <Badge tone="green">key set</Badge> : <Badge tone="amber">not connected</Badge>}
                      <button type="button" onClick={async () => setTest(await ops.tutorTest())} className="font-semibold text-blue-deep">Test</button>
                      {test && <span className={test.ok ? "text-green-700" : "text-amber-700"}>{test.message}</span>}
                    </span>
                  )}
                  {k === "maintenance" && (
                    <span className="mt-2 flex flex-col gap-2">
                      <label className={field}>Message<input value={msg.maintenance_message} onChange={(e) => setMsg({ ...msg, maintenance_message: e.target.value })} placeholder="We're upgrading Aptora. Back soon." className={inputCls} /></label>
                      <label className={field}>Back by (shown as written)<input value={msg.maintenance_until} onChange={(e) => setMsg({ ...msg, maintenance_until: e.target.value })} placeholder="around 9 PM Eastern" className={inputCls} /></label>
                      <span className="rounded-lg border border-dashed border-slate-300 bg-slate-50 p-2 text-[12px]"><strong>Preview:</strong> Aptora is down for maintenance. {msg.maintenance_message} {msg.maintenance_until && `Back ${msg.maintenance_until}.`}</span>
                      {(msg.maintenance_message !== c.maintenance_message || msg.maintenance_until !== c.maintenance_until) && (
                        <button type="button" className="btn btn-secondary btn-sm self-start" onClick={() => save("Update maintenance message", msg, <>Message: “{msg.maintenance_message || "(default)"}” · Back by: {msg.maintenance_until || "—"}</>)}>Save message</button>
                      )}
                    </span>
                  )}
                </span>
                <Toggle checked={on} label={label} onChange={(v) => save(`${v ? "Turn on" : "Turn off"} ${label.toLowerCase()}`, { [k]: v },
                  <><strong>{label}</strong>: {on ? "on" : "off"} → <strong>{v ? "on" : "off"}</strong><br /><span className="text-slate">{desc}</span></>, danger)} />
              </div>
            );
          })}
        </Panel>
        <Panel title="Announcement banner">
          <div className="flex flex-col gap-2.5">
            <label className={field}>Text<textarea rows={2} value={banner.banner_text} onChange={(e) => setBanner({ ...banner, banner_text: e.target.value })} placeholder="Leave empty for no banner" className={`${inputCls} h-auto py-2`} /></label>
            <div className="grid grid-cols-2 gap-2">
              <label className={field}>Who sees it<select value={banner.banner_audience} onChange={(e) => setBanner({ ...banner, banner_audience: e.target.value })} className={inputCls}><option value="all">Students and parents</option><option value="student">Students</option><option value="parent">Parents</option></select></label>
              <label className={field}>Tone<select value={banner.banner_tone} onChange={(e) => setBanner({ ...banner, banner_tone: e.target.value })} className={inputCls}><option value="info">Info</option><option value="warning">Warning</option></select></label>
              <label className={field}>Starts<input type="datetime-local" value={banner.banner_start} onChange={(e) => setBanner({ ...banner, banner_start: e.target.value })} className={inputCls} /></label>
              <label className={field}>Ends<input type="datetime-local" value={banner.banner_end} onChange={(e) => setBanner({ ...banner, banner_end: e.target.value })} className={inputCls} /></label>
            </div>
            {banner.banner_text && <div className={`rounded-lg px-3 py-2 text-[13px] font-medium ${banner.banner_tone === "warning" ? "bg-amber-50 text-amber-900" : "bg-sky text-blue-deep"}`}>{banner.banner_text}</div>}
            <button type="button" className="btn btn-primary btn-sm self-start"
              onClick={() => save("Update the announcement banner", { ...banner, banner_start: local(banner.banner_start), banner_end: local(banner.banner_end) },
                <>{banner.banner_text ? <>“{banner.banner_text}” for {banner.banner_audience === "all" ? "students and parents" : `${banner.banner_audience}s`}{banner.banner_start && `, from ${when(local(banner.banner_start))}`}{banner.banner_end && ` until ${when(local(banner.banner_end))}`}</> : "Remove the banner"}</>)}>Save banner</button>
          </div>
        </Panel>
      </div>
      <Flags flags={d.flags} onChange={(flags) => setState({ ...d, flags })} ask={ask} />
    </>
  );
}

function Flags({ flags, onChange, ask }: { flags: Flag[]; onChange: (f: Flag[]) => void; ask: (p: Pending) => void }) {
  const [adding, setAdding] = useState({ key: "", description: "" });
  const [rollouts, setRollouts] = useState<Record<number, string>>({});
  const apply = (title: string, body: Record<string, unknown>, changes: ReactNode, danger = false) =>
    ask({ title, changes, cta: "Apply", danger, run: async (reason) => onChange((await ops.flag({ ...body, reason })).flags) });
  return (
    <Panel title="Feature flags" pad={false} actions={<span className="text-[12px] text-slate">Read by the app from /api/status/</span>}>
      <div className="overflow-x-auto">
        <table className="w-full min-w-[640px] text-left text-[13px]">
          <thead className="bg-slate-50 text-slate-600"><tr><th className="px-4 py-2 font-semibold">Flag</th><th className="px-2 py-2 font-semibold">Description</th><th className="px-2 py-2 font-semibold">Rollout</th><th className="px-2 py-2 font-semibold">On</th><th /></tr></thead>
          <tbody>
            {flags.map((f) => (
              <tr key={f.id} className="border-t border-slate-100">
                <td className="px-4 py-2 font-mono text-[12px] font-semibold">{f.key}</td>
                <td className="px-2 py-2 text-slate-600">{f.description || "—"}</td>
                <td className="px-2 py-2">
                  <span className="flex items-center gap-1">
                    <input type="number" min={0} max={100} value={rollouts[f.id] ?? String(f.rollout)} onChange={(e) => setRollouts({ ...rollouts, [f.id]: e.target.value })} aria-label={`${f.key} rollout percent`} className={`${inputCls} h-8 w-[70px]`} />%
                    {rollouts[f.id] !== undefined && rollouts[f.id] !== String(f.rollout) && (
                      <button type="button" className="text-[12px] font-semibold text-blue-deep" onClick={() => apply(`Change ${f.key} rollout`, { id: f.id, rollout: Number(rollouts[f.id]) }, <>{f.key}: {f.rollout}% → {rollouts[f.id]}% of signed-in users</>)}>Save</button>
                    )}
                  </span>
                </td>
                <td className="px-2 py-2"><Toggle checked={f.enabled} label={f.key} onChange={(v) => apply(`${v ? "Enable" : "Disable"} ${f.key}`, { id: f.id, enabled: v }, <>{f.key}: {f.enabled ? "on" : "off"} → {v ? "on" : "off"}</>)} /></td>
                <td className="px-2 py-2"><button type="button" aria-label={`Delete ${f.key}`} onClick={() => apply(`Delete ${f.key}`, { id: f.id, delete: true }, <>Removes the flag. Code that checks it will see it as off.</>, true)} className="cursor-pointer rounded p-1 text-slate hover:text-red-600"><Trash2 className="size-4" /></button></td>
              </tr>
            ))}
            {!flags.length && <tr><td colSpan={5} className="px-4 py-4 text-slate">No flags yet.</td></tr>}
          </tbody>
        </table>
      </div>
      <form className="flex flex-wrap items-end gap-2 border-t border-line px-4 py-3" onSubmit={(e) => {
        e.preventDefault();
        if (!adding.key.trim()) return;
        apply(`Create flag ${adding.key}`, { key: adding.key, description: adding.description, enabled: false, rollout: 100 }, <>New flag <strong>{adding.key}</strong>, off.</>);
        setAdding({ key: "", description: "" });
      }}>
        <label className={field}>Key<input value={adding.key} onChange={(e) => setAdding({ ...adding, key: e.target.value })} placeholder="new-practice-ui" className={`${inputCls} font-mono`} /></label>
        <label className={`${field} min-w-[220px] flex-1`}>Description<input value={adding.description} onChange={(e) => setAdding({ ...adding, description: e.target.value })} className={inputCls} /></label>
        <button type="submit" className="btn btn-secondary btn-sm"><Plus className="size-3.5" />Add flag</button>
      </form>
    </Panel>
  );
}

function Users({ ask }: { ask: (p: Pending) => void }) {
  const { admin } = useAdmin();
  const toast = useToast();
  const [params] = useSearchParams();
  const [q, setQ] = useState("");
  const [list, setList] = useState<UserCard[] | null>(null);
  const [picked, setPicked] = useState<{ user: UserCard; links: { id: number; parent: string; student: string; status: string }[] } | null>(null);
  useEffect(() => {
    const t = setTimeout(() => ops.users(q).then((r) => setList(r.users)).catch(() => setList([])), 200);
    return () => clearTimeout(t);
  }, [q]);
  const pick = async (id: number) => {
    const r = await ops.userAction(id, "detail");
    setPicked({ user: r.user!, links: r.links ?? [] });
  };
  useEffect(() => {
    const id = Number(params.get("user"));
    if (id) void pick(id);
  }, [params]);
  const owner = admin?.role === "owner";
  const act = (action: string, title: string, changes: ReactNode, opts: { danger?: boolean; confirm?: boolean; extra?: Record<string, unknown>; done?: string } = {}) => {
    const u = picked!.user;
    ask({
      title, changes, cta: title.split(" ")[0], danger: opts.danger, confirm: opts.confirm ? u.email : undefined,
      run: async (reason, typed) => {
        const r = await ops.userAction(u.id, action, { reason, confirm: typed, ...opts.extra });
        if (r.deleted) setPicked(null);
        else if (r.data) {
          const url = URL.createObjectURL(new Blob([JSON.stringify(r.data, null, 2)], { type: "application/json" }));
          const a = document.createElement("a");
          a.href = url;
          a.download = `aptora-user-${u.id}.json`;
          a.click();
          URL.revokeObjectURL(url);
        } else if (r.user) setPicked({ user: r.user, links: r.links ?? [] });
        toast.show({ tone: "dark", text: opts.done ?? "Done" });
        setList((await ops.users(q)).users);
      },
    });
  };
  return (
    <Panel title="User actions">
      <label className="mb-2 flex h-9 items-center gap-2 rounded-[9px] border border-slate-300 px-2.5">
        <Search className="size-4 text-slate" aria-hidden="true" />
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Email, name or user id" aria-label="Find a user" className="flex-1 bg-transparent text-[13px] outline-none" />
      </label>
      {!picked && (
        <ul className="flex max-h-[260px] flex-col overflow-auto">
          {list === null && <Loading rows={3} />}
          {list?.map((u) => (
            <li key={u.id}><button type="button" onClick={() => pick(u.id)} className="flex w-full cursor-pointer items-center gap-2 rounded-lg px-2 py-1.5 text-left text-[13px] hover:bg-slate-50">
              <span className="min-w-0 flex-1 truncate"><strong>{u.name}</strong> <span className="text-slate">{u.email}</span></span>
              <Badge tone="blue">{u.role}</Badge>{!u.active && <Badge tone="red">suspended</Badge>}
            </button></li>
          ))}
          {list?.length === 0 && <li className="px-2 py-3 text-[13px] text-slate">No users match.</li>}
        </ul>
      )}
      {picked && (
        <div className="flex flex-col gap-3">
          <div className="flex flex-wrap items-center gap-2 rounded-xl bg-slate-50 p-3 text-[13px]">
            <span className="min-w-0 flex-1"><strong>{picked.user.name}</strong> · <span className="font-mono">{picked.user.email}</span></span>
            <Badge tone="blue">{picked.user.role}</Badge>{picked.user.active ? <Badge tone="green">active</Badge> : <Badge tone="red">suspended</Badge>}
            <Link to={`/ops/database/users/${picked.user.id}`} className="font-semibold">Details</Link>
            <button type="button" onClick={() => setPicked(null)} className="text-slate">Change</button>
          </div>
          <div className="grid grid-cols-2 gap-2 max-[520px]:grid-cols-1">
            {!picked.user.verified && <button type="button" className="btn btn-secondary btn-sm" onClick={() => act("resend_verification", "Resend verification code", <>Emails a new 6-digit code to {picked.user.email}.</>, { done: "Code sent" })}>Resend verification</button>}
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => act("password_reset", "Send password reset", <>Emails a reset link to {picked.user.email}. Their current password keeps working until they use it.</>, { done: "Reset link sent" })}>Send password reset</button>
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => act("sign_out", "Sign out everywhere", <>Ends every session for {picked.user.email}. They'll need to sign in again.</>, { done: "Signed out" })}>Sign out all sessions</button>
            {picked.user.active
              ? <button type="button" className="btn btn-secondary btn-sm text-red-700" onClick={() => act("suspend", "Suspend account", <>{picked.user.email} can't sign in and is signed out everywhere. Their data stays. You can unsuspend later.</>, { danger: true, confirm: true, done: "Suspended" })}>Suspend</button>
              : <button type="button" className="btn btn-secondary btn-sm" onClick={() => act("unsuspend", "Unsuspend account", <>{picked.user.email} can sign in again.</>, { done: "Unsuspended" })}>Unsuspend</button>}
            {picked.links.map((l) => (
              <button key={l.id} type="button" className="btn btn-secondary btn-sm" onClick={() => act("disconnect_parent", "Disconnect parent", <>Ends the connection {l.parent} → {l.student}. The parent stops seeing progress.</>, { extra: { link: l.id }, done: "Disconnected" })}>Disconnect {l.parent}</button>
            ))}
            <button type="button" disabled={!owner} title={owner ? "" : "Owners only"} className="btn btn-secondary btn-sm disabled:opacity-50" onClick={() => act("export", "Export user data", <>Downloads everything stored for {picked.user.email}, including private tutor chats and notes.</>, { done: "Exported" })}>Export data{!owner && " (owners)"}</button>
            <button type="button" disabled={!owner} title={owner ? "" : "Owners only"} className="btn btn-sm border border-red-200 bg-white text-red-700 disabled:opacity-50" onClick={() => act("delete", "Delete account", <>Permanently deletes {picked.user.email} and all of their progress, notes, tutor chats and parent connections. This can't be undone.</>, { danger: true, confirm: true, done: "Deleted" })}>Delete account{!owner && " (owners)"}</button>
          </div>
        </div>
      )}
    </Panel>
  );
}

function Jobs({ ask }: { ask: (p: Pending) => void }) {
  const { data, error, reload } = useLoad("ops-jobs", ops.jobs);
  const [state, setState] = useState<typeof data>(null);
  const [dry, setDry] = useState(true);
  const d = state ?? data;
  return (
    <Panel title="Scheduled jobs" actions={
      <span className="flex items-center gap-2">
        <label className="flex items-center gap-1.5 text-[12px] font-semibold"><input type="checkbox" checked={dry} onChange={(e) => setDry(e.target.checked)} className="accent-blue-deep" />Dry run</label>
        <button type="button" className="btn btn-primary btn-sm" onClick={() => ask({
          title: dry ? "Dry run: send_digests" : "Run send_digests now", cta: "Run", danger: !dry,
          changes: dry ? <>Counts the reports and alerts that are due today without sending or logging them.</> : <>Sends every report and alert that's due today. Anything already sent today is skipped.</>,
          run: async (reason) => setState(await ops.runJob(dry, reason)),
        })}><Play className="size-3.5" />Run now</button>
      </span>}>
      {error && <Failed onRetry={reload} />}
      {!d && !error && <Loading rows={4} />}
      {d && (
        <div className="flex flex-col gap-3 text-[13px]">
          <p><strong>send_digests</strong> · weekly and monthly parent reports, student weekly emails, streak alerts. It runs when your Railway cron calls it (daily).</p>
          <p className="text-slate">Last scheduled run: {d.last_scheduled ? `${when(d.last_scheduled.started)} (${ago(d.last_scheduled.started)}), ${d.last_scheduled.sent} sent` : "none recorded. Check that the Railway cron service exists."}</p>
          <ul className="flex max-h-[240px] flex-col overflow-auto rounded-xl border border-line">
            {d.runs.map((r) => (
              <li key={r.id} className="flex flex-col gap-0.5 border-b border-slate-100 px-3 py-2 last:border-0">
                <span className="flex flex-wrap items-center gap-2">
                  {r.ok ? <CheckCircle2 className="size-4 text-green-600" aria-label="OK" /> : <XCircle className="size-4 text-red-600" aria-label="Failed" />}
                  <span className="tabular-nums">{when(r.started)}</span>{r.dry_run && <Badge tone="gray">dry run</Badge>}
                  <span className="font-semibold">{r.dry_run ? "would send" : "sent"} {r.sent}</span><span className="text-slate">by {r.by}</span>
                </span>
                {r.output && <span className="whitespace-pre-line pl-6 text-[12px] text-slate">{r.output}</span>}
              </li>
            ))}
            {!d.runs.length && <li className="px-3 py-3 text-slate">No runs yet.</li>}
          </ul>
        </div>
      )}
    </Panel>
  );
}

function Health() {
  const { data, error, reload } = useLoad("ops-health", ops.health);
  const mb = (b: number | null) => (b === null ? "unknown" : b > 1e9 ? `${(b / 1e9).toFixed(2)} GB` : `${(b / 1e6).toFixed(1)} MB`);
  return (
    <Panel title="System health" actions={<button type="button" onClick={reload} className="text-[12px] font-semibold text-blue-deep">Refresh</button>}>
      {error && <Failed onRetry={reload} />}
      {!data && !error && <Loading rows={3} />}
      {data && (
        <div className="flex flex-col gap-4">
          <div className="grid grid-cols-[repeat(auto-fill,minmax(170px,1fr))] gap-3">
            <Tile icon={<Activity className="size-4" />} label="API" value={data.api === "ok" ? "Responding" : data.api} good={data.api === "ok"} />
            <Tile icon={<DbIcon className="size-4" />} label={`Database (${data.db_vendor})`} value={mb(data.db_bytes)} good />
            <Tile icon={<AlertTriangle className="size-4" />} label="Server errors, 24h" value={num(data.server_errors_24h)} good={data.server_errors_24h === 0} />
            <Tile icon={<Mail className="size-4" />} label="Email failures, 24h" value={num(data.email_failures_24h)} good={data.email_failures_24h === 0} />
          </div>
          <div className="grid gap-4 min-[900px]:grid-cols-2">
            <div>
              <p className="mb-2 text-[12px] font-semibold text-slate">Errors per day, last 7 days</p>
              <div className="flex h-20 items-end gap-2">
                {data.days.map((d) => {
                  const max = Math.max(1, ...data.days.map((x) => x.server + x.email));
                  return (
                    <span key={d.date} className="flex flex-1 flex-col items-center gap-1" title={`${d.date}: ${d.server} server, ${d.email} email`}>
                      <span className="flex w-full flex-col justify-end gap-[2px]" style={{ height: 56 }}>
                        {d.email > 0 && <span className="w-full rounded-t-sm bg-amber-500" style={{ height: `${(d.email / max) * 56}px` }} />}
                        {d.server > 0 && <span className="w-full rounded-t-sm bg-red-500" style={{ height: `${(d.server / max) * 56}px` }} />}
                        {!d.server && !d.email && <span className="h-[2px] w-full bg-slate-200" />}
                      </span>
                      <span className="text-[10px] text-slate">{new Date(`${d.date}T12:00:00`).toLocaleDateString("en-US", { weekday: "short" })}</span>
                    </span>
                  );
                })}
              </div>
              <p className="mt-1 flex gap-3 text-[11px] text-slate"><span className="flex items-center gap-1"><span className="size-2 rounded-sm bg-red-500" />server</span><span className="flex items-center gap-1"><span className="size-2 rounded-sm bg-amber-500" />email</span></p>
            </div>
            <div>
              <p className="mb-2 text-[12px] font-semibold text-slate">Latest errors</p>
              <ul className="flex max-h-[140px] flex-col gap-1 overflow-auto text-[12px]">
                {data.recent.map((e, i) => <li key={i} className="truncate"><Badge tone={e.kind === "server" ? "red" : "amber"}>{e.kind}</Badge> <span className="text-slate">{when(e.at)}</span> {e.path} · {e.message}</li>)}
                {!data.recent.length && <li className="text-slate">None recorded.</li>}
              </ul>
            </div>
          </div>
        </div>
      )}
    </Panel>
  );
}

function Tile({ icon, label, value, good }: { icon: ReactNode; label: string; value: string; good: boolean }) {
  return (
    <div className="flex flex-col gap-1 rounded-xl border border-line p-3">
      <span className="flex items-center gap-1.5 text-[12px] font-semibold text-slate">{icon}{label}</span>
      <span className="flex items-center gap-1.5 font-display text-lg font-extrabold">{good ? <CheckCircle2 className="size-4 text-green-600" aria-label="OK" /> : <AlertTriangle className="size-4 text-amber-600" aria-label="Attention" />}{value}</span>
    </div>
  );
}
