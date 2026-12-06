import { Check, Minus, Send, ShieldAlert, ShieldCheck, UserPlus } from "lucide-react";
import { useState, type ReactNode } from "react";
import { useToast } from "../../components/ds/feedback";
import { Badge, Failed, field, initials, inputCls, Loading, OpsShell, Panel, ReasonDialog, Toggle } from "../../components/ops/ui";
import { ApiError } from "../../lib/api";
import { useLoad } from "../../lib/courses";
import { ago, device, ops, when, type AdminsData } from "../../lib/ops";

const MATRIX: [string, boolean, boolean][] = [
  ["View analytics, database, audit log", true, true],
  ["Edit and publish content", true, true],
  ["Platform switches, flags, announcements", true, true],
  ["Resend codes, reset passwords, suspend users", true, true],
  ["Reveal private data (tutor chats, notes, goals)", true, false],
  ["Export a user's data", true, false],
  ["Delete user accounts", true, false],
  ["Invite, remove and change admins", true, false],
];

export default function OpsAdmins() {
  const toast = useToast();
  const { data, error, reload } = useLoad("ops-admins", ops.admins);
  const [state, setState] = useState<AdminsData | null>(null);
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("admin");
  const [err, setErr] = useState("");
  const [pending, setPending] = useState<{ title: string; changes: ReactNode; danger?: boolean; run: (reason: string) => Promise<AdminsData> } | null>(null);
  const d = state ?? data;
  const run = async (fn: () => Promise<AdminsData>, msg: string) => {
    try {
      setState(await fn());
      toast.show({ tone: "dark", text: msg });
    } catch (e) {
      toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "That didn't work." });
    }
  };
  const can = !!d?.can_manage;
  return (
    <OpsShell title="Admins">
      {error && <Panel><Failed onRetry={reload} /></Panel>}
      {!d && !error && <Panel pad={false}><Loading rows={5} /></Panel>}
      {d && (
        <>
          {!can && <p className="rounded-xl bg-amber-50 px-3 py-2 text-[13px] text-amber-900">Only owners can invite, remove or change admins. You can see the list.</p>}
          <Panel title="Admin accounts" pad={false}>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[760px] text-left text-[13px]">
                <thead className="bg-slate-50 text-slate-600"><tr>
                  <th className="px-4 py-2 font-semibold">Admin</th><th className="px-2 py-2 font-semibold">Role</th><th className="px-2 py-2 font-semibold">Two-factor</th>
                  <th className="px-2 py-2 font-semibold">Last sign-in</th><th className="px-2 py-2 font-semibold">Sessions</th><th />
                </tr></thead>
                <tbody>
                  {d.admins.map((a) => {
                    const lastOwner = a.role === "owner" && d.owners <= 1;
                    return (
                      <tr key={a.id} className="border-t border-slate-100 align-top">
                        <td className="px-4 py-3">
                          <span className="flex items-center gap-2.5">
                            <span className="grid size-8 shrink-0 place-items-center rounded-full text-xs font-bold text-white" style={{ background: a.color }}>{initials(a)}</span>
                            <span><span className="block font-semibold">{a.name}{a.me && <span className="ml-1 text-slate">(you)</span>}</span><span className="text-[12px] text-slate">{a.email}</span></span>
                          </span>
                        </td>
                        <td className="px-2 py-3">
                          {can ? (
                            <select aria-label={`Role for ${a.name}`} value={a.role} disabled={lastOwner} title={lastOwner ? "There must always be at least one owner" : ""}
                              onChange={(e) => setPending({ title: `Make ${a.name} ${e.target.value === "owner" ? "an owner" : "an admin"}`, changes: <>{a.role} → <strong>{e.target.value}</strong></>, run: (reason) => ops.adminAction(a.id, "role", { role: e.target.value, reason }) })}
                              className={`${inputCls} h-8 disabled:opacity-60`}><option value="owner">Owner</option><option value="admin">Admin</option></select>
                          ) : <Badge tone={a.role === "owner" ? "navy" : "blue"}>{a.role}</Badge>}
                          {lastOwner && can && <p className="mt-1 max-w-[150px] text-[11px] text-slate">Last owner: can't be demoted or removed.</p>}
                        </td>
                        <td className="px-2 py-3">
                          <span className="flex flex-col gap-1.5">
                            {a.totp_enabled ? <span className="flex items-center gap-1 text-green-700"><ShieldCheck className="size-4" />On</span> : <span className="flex items-center gap-1 text-amber-700"><ShieldAlert className="size-4" />Not set up</span>}
                            {can && <label className="flex items-center gap-2 text-[12px] text-slate"><Toggle checked={a.require_2fa} label={`Require two-factor for ${a.name}`}
                              onChange={(v) => setPending({ title: `${v ? "Require" : "Stop requiring"} two-factor for ${a.name}`, changes: v ? <>They must set up an authenticator app before using the console.</> : <>They can turn two-factor off. Not recommended.</>, danger: !v, run: (reason) => ops.adminAction(a.id, "require_2fa", { value: v, reason }) })} />Required</label>}
                          </span>
                        </td>
                        <td className="px-2 py-3 text-slate">{a.last_sign_in ? `${when(a.last_sign_in)} · ${ago(a.last_sign_in)}` : "Never"}</td>
                        <td className="px-2 py-3">
                          {a.sessions.length ? a.sessions.map((s) => (
                            <span key={s.id} className="mb-1 flex items-center gap-2 text-[12px]">
                              <span className="text-slate">{device(s.device)} · {s.ip ?? "?"} · {ago(s.last_seen)}</span>
                              {can && <button type="button" onClick={() => run(() => ops.adminAction(a.id, "revoke_session", { session: s.id }), "Session revoked")} className="font-semibold text-red-700">Revoke</button>}
                            </span>
                          )) : <span className="text-[12px] text-slate">None</span>}
                        </td>
                        <td className="px-4 py-3 text-right">
                          {can && !a.me && (
                            <button type="button" disabled={lastOwner} title={lastOwner ? "You can't remove the last owner" : ""}
                              onClick={() => setPending({ title: `Remove ${a.name}`, danger: true, changes: <>{a.email} loses console access immediately and is signed out. Their audit history stays.</>, run: (reason) => ops.adminAction(a.id, "remove", { reason }) })}
                              className="text-[13px] font-semibold text-red-700 disabled:cursor-not-allowed disabled:text-slate-300">Remove</button>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </Panel>

          <div className="grid gap-3 min-[1000px]:grid-cols-2">
            <Panel title="Invite an admin">
              <form className="flex flex-wrap items-end gap-2" onSubmit={async (e) => {
                e.preventDefault();
                setErr("");
                try {
                  setState(await ops.inviteAdmin(email.trim(), role));
                  setEmail("");
                  toast.show({ tone: "dark", text: "Invite sent" });
                } catch (ex) {
                  setErr(ex instanceof ApiError ? ex.fields.email || ex.message : "Couldn't send the invite.");
                }
              }}>
                <label className={`${field} min-w-[220px] flex-1`}>Email<input type="email" value={email} disabled={!can} onChange={(e) => setEmail(e.target.value)} className={inputCls} /></label>
                <label className={field}>Role<select value={role} disabled={!can} onChange={(e) => setRole(e.target.value)} className={inputCls}><option value="admin">Admin</option><option value="owner">Owner</option></select></label>
                <button type="submit" disabled={!can || !email.trim()} className="btn btn-primary btn-sm disabled:opacity-50"><UserPlus className="size-3.5" />Send invite</button>
              </form>
              {err && <p role="alert" className="mt-2 text-[13px] text-red-600">{err}</p>}
              <p className="mt-2 text-[12px] text-slate">Invite links expire in 7 days. New admins set up two-factor right after creating their account.</p>
              <div className="mt-3 flex flex-col gap-1.5">
                <p className="text-[12px] font-semibold text-slate">Pending invites</p>
                {d.invites.map((i) => (
                  <div key={i.id} className="flex flex-wrap items-center gap-2 rounded-lg border border-dashed border-slate-300 px-3 py-2 text-[13px]">
                    <span className="min-w-0 flex-1"><strong>{i.email}</strong> <Badge tone="blue">{i.role}</Badge>
                      <span className="block text-[12px] text-slate">Sent {when(i.created)} by {i.by} · {i.expired ? "expired" : `expires ${when(i.expires, false)}`}</span></span>
                    {can && <button type="button" onClick={() => run(() => ops.inviteAction(i.id, "resend"), "Invite sent again")} className="flex items-center gap-1 font-semibold text-blue-deep"><Send className="size-3.5" />Resend</button>}
                    {can && <button type="button" onClick={() => run(() => ops.inviteAction(i.id, "cancel"), "Invite cancelled")} className="font-semibold text-red-700">Cancel</button>}
                  </div>
                ))}
                {!d.invites.length && <p className="text-[13px] text-slate">None.</p>}
              </div>
            </Panel>
            <Panel title="What each role can do" pad={false}>
              <table className="w-full text-left text-[13px]">
                <thead className="bg-slate-50 text-slate-600"><tr><th className="px-4 py-2 font-semibold">Permission</th><th className="px-2 py-2 text-center font-semibold">Owner</th><th className="px-2 py-2 text-center font-semibold">Admin</th></tr></thead>
                <tbody>{MATRIX.map(([p, o, a]) => (
                  <tr key={p} className="border-t border-slate-100"><td className="px-4 py-1.5">{p}</td>
                    {[o, a].map((v, i) => <td key={i} className="px-2 text-center">{v ? <Check className="mx-auto size-4 text-green-600" aria-label="Yes" /> : <Minus className="mx-auto size-4 text-slate-300" aria-label="No" />}</td>)}</tr>
                ))}</tbody>
              </table>
            </Panel>
          </div>
        </>
      )}
      <ReasonDialog open={!!pending} title={pending?.title ?? ""} changes={pending?.changes} danger={pending?.danger} cta="Confirm" onClose={() => setPending(null)}
        onConfirm={async (reason) => { setState(await pending!.run(reason)); toast.show({ tone: "dark", text: "Saved" }); }} />
    </OpsShell>
  );
}
