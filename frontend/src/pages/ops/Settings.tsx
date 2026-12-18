import QRCode from "qrcode";
import { Copy, ShieldAlert, ShieldCheck } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { useLocation } from "react-router";
import { useToast } from "../../components/ds/feedback";
import { Badge, field, initials, inputCls, Loading, OpsShell, Panel, Toggle } from "../../components/ops/ui";
import { ApiError } from "../../lib/api";
import { useLoad } from "../../lib/courses";
import { ago, device, ops, setAdmin, useAdmin, when, type Admin } from "../../lib/ops";

const COLORS = ["#2563eb", "#101c38", "#16a34a", "#d97706", "#dc2626", "#7c3aed", "#0891b2"];
const ZONES = ["America/New_York", "America/Chicago", "America/Denver", "America/Los_Angeles", "UTC"];

export default function OpsSettings() {
  const { admin } = useAdmin();
  const { hash } = useLocation();
  useEffect(() => {
    if (hash) setTimeout(() => document.getElementById(hash.slice(1))?.scrollIntoView({ block: "start" }), 100);
  }, [hash]);
  return (
    <OpsShell title="Settings">
      {admin && (
        <div className="flex max-w-[860px] flex-col gap-3">
          {admin.needs_2fa_setup && (
            <p className="flex items-start gap-2 rounded-xl border border-amber-200 bg-amber-50 px-3 py-2.5 text-[13px] text-amber-900">
              <ShieldAlert className="mt-0.5 size-4 shrink-0" />Set up two-factor sign-in below. The rest of the console unlocks once it's on.
            </p>
          )}
          <TwoFactor admin={admin} />
          {!admin.needs_2fa_setup && (
            <>
              <Profile admin={admin} />
              <Email admin={admin} />
              <Password />
              <Sessions />
              <Prefs admin={admin} />
            </>
          )}
        </div>
      )}
    </OpsShell>
  );
}

function useSaver() {
  const toast = useToast();
  return async (fn: () => Promise<{ admin?: Admin } | unknown>, msg: string, setErr?: (e: Record<string, string>) => void) => {
    setErr?.({});
    try {
      const r = (await fn()) as { admin?: Admin };
      if (r && r.admin) setAdmin(r.admin);
      toast.show({ tone: "dark", text: msg });
      return true;
    } catch (e) {
      if (e instanceof ApiError && setErr && Object.keys(e.fields).length) setErr(e.fields);
      else toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "That didn't work." });
      return false;
    }
  };
}

const Err = ({ m }: { m?: string }) => (m ? <span role="alert" className="text-[12px] font-medium text-red-600">{m}</span> : null);

function Profile({ admin }: { admin: Admin }) {
  const save = useSaver();
  const [name, setName] = useState(admin.name);
  const [color, setColor] = useState(admin.color);
  const [errs, setErrs] = useState<Record<string, string>>({});
  return (
    <Panel title="Profile">
      <div className="flex flex-wrap items-end gap-4">
        <span className="grid size-14 place-items-center rounded-full font-display text-lg font-extrabold text-white" style={{ background: color }}>{initials({ name, email: admin.email })}</span>
        <label className={`${field} min-w-[220px] flex-1`}>Name<input value={name} onChange={(e) => setName(e.target.value)} className={inputCls} /><Err m={errs.name} /></label>
        <div className={field}>Avatar color
          <div className="flex gap-1.5" role="radiogroup" aria-label="Avatar color">
            {COLORS.map((c) => <button key={c} type="button" role="radio" aria-checked={color === c} aria-label={c} onClick={() => setColor(c)}
              className="size-8 cursor-pointer rounded-full border-2 border-white" style={{ background: c, boxShadow: `0 0 0 ${color === c ? "2px #101c38" : "1px #e2e8f0"}` }} />)}
          </div>
        </div>
      </div>
      <button type="button" className="btn btn-primary btn-sm mt-3" onClick={() => save(() => ops.profile({ name, color }), "Profile saved", setErrs)}>Save profile</button>
    </Panel>
  );
}

function Email({ admin }: { admin: Admin }) {
  const save = useSaver();
  const [email, setEmail] = useState("");
  const [pw, setPw] = useState("");
  const [code, setCode] = useState("");
  const [errs, setErrs] = useState<Record<string, string>>({});
  return (
    <Panel title="Email">
      <p className="mb-3 text-[13px]">Signed in as <strong>{admin.email}</strong>.</p>
      {admin.pending_email ? (
        <div className="flex flex-wrap items-end gap-2">
          <label className={field}>Code sent to {admin.pending_email}<input value={code} onChange={(e) => setCode(e.target.value)} inputMode="numeric" className={`${inputCls} font-mono tracking-[0.2em]`} /><Err m={errs.code} /></label>
          <button type="button" className="btn btn-primary btn-sm" onClick={() => save(() => ops.emailConfirm(code), "Email changed", setErrs)}>Confirm</button>
        </div>
      ) : (
        <div className="flex flex-wrap items-end gap-2">
          <label className={`${field} min-w-[220px] flex-1`}>New email<input type="email" value={email} onChange={(e) => setEmail(e.target.value)} className={inputCls} /><Err m={errs.email} /></label>
          <label className={field}>Current password<input type="password" autoComplete="current-password" value={pw} onChange={(e) => setPw(e.target.value)} className={inputCls} /><Err m={errs.password} /></label>
          <button type="button" className="btn btn-secondary btn-sm" disabled={!email} onClick={async () => { if (await save(() => ops.email(email, pw), "Code sent to the new address", setErrs)) setPw(""); }}>Send code</button>
        </div>
      )}
    </Panel>
  );
}

function Password() {
  const save = useSaver();
  const [cur, setCur] = useState("");
  const [next, setNext] = useState("");
  const [errs, setErrs] = useState<Record<string, string>>({});
  return (
    <Panel title="Password">
      <div className="flex flex-wrap items-end gap-2">
        <label className={`${field} flex-1`}>Current password<input type="password" autoComplete="current-password" value={cur} onChange={(e) => setCur(e.target.value)} className={inputCls} /><Err m={errs.current} /></label>
        <label className={`${field} flex-1`}>New password<input type="password" autoComplete="new-password" value={next} onChange={(e) => setNext(e.target.value)} className={inputCls} /><Err m={errs.new} /></label>
        <button type="button" className="btn btn-secondary btn-sm" onClick={async () => { if (await save(() => ops.password(cur, next), "Password updated. Other sessions were signed out.", setErrs)) { setCur(""); setNext(""); } }}>Update password</button>
      </div>
    </Panel>
  );
}

function Codes({ codes, onDone }: { codes: string[]; onDone: () => void }) {
  const toast = useToast();
  return (
    <div className="flex flex-col gap-2 rounded-xl border border-amber-200 bg-amber-50 p-3">
      <p className="text-[13px] font-semibold">Save these recovery codes somewhere safe. Each works once if you lose your phone. They won't be shown again.</p>
      <div className="grid grid-cols-2 gap-1.5 font-mono text-[14px] min-[520px]:grid-cols-4">{codes.map((c) => <span key={c} className="rounded bg-white px-2 py-1 text-center">{c}</span>)}</div>
      <div className="flex gap-2">
        <button type="button" className="btn btn-secondary btn-sm" onClick={() => { void navigator.clipboard?.writeText(codes.join("\n")); toast.show({ tone: "dark", text: "Copied" }); }}><Copy className="size-3.5" />Copy</button>
        <button type="button" className="btn btn-primary btn-sm" onClick={onDone}>I've saved them</button>
      </div>
    </div>
  );
}

function TwoFactor({ admin }: { admin: Admin }) {
  const save = useSaver();
  const [setup, setSetup] = useState<{ secret: string; uri: string; qr: string } | null>(null);
  const [code, setCode] = useState("");
  const [codes, setCodes] = useState<string[] | null>(null);
  const [pw, setPw] = useState("");
  const [errs, setErrs] = useState<Record<string, string>>({});
  const start = async () => {
    try {
      const r = await ops.twoFactor("start");
      setSetup({ secret: r.secret!, uri: r.uri!, qr: await QRCode.toDataURL(r.uri!, { margin: 1, width: 180 }) });
    } catch (e) {
      setErrs({ code: e instanceof ApiError ? e.message : "Couldn't start setup." });
    }
  };
  const confirm = async () => {
    setErrs({});
    try {
      const r = await ops.twoFactor("confirm", { code });
      setCodes(r.recovery_codes ?? []);
      setSetup(null);
      setCode("");
      if (r.admin) setAdmin(r.admin);
    } catch (e) {
      setErrs(e instanceof ApiError ? { code: e.fields.code || e.message } : { code: "Couldn't verify." });
    }
  };
  return (
    <Panel title={<span id="two-factor" className="flex scroll-mt-24 items-center gap-2">Two-factor sign-in {admin.totp_enabled ? <Badge tone="green">on</Badge> : <Badge tone="amber">off</Badge>}</span>}>
      {codes ? <Codes codes={codes} onDone={() => setCodes(null)} />
        : admin.totp_enabled ? (
          <div className="flex flex-col gap-3 text-[13px]">
            <p className="flex items-center gap-2"><ShieldCheck className="size-4 text-green-600" />Your authenticator app is connected. {admin.recovery_left} recovery code{admin.recovery_left === 1 ? "" : "s"} left.</p>
            <div className="flex flex-wrap items-end gap-2">
              <label className={field}>Code from your app<input value={code} onChange={(e) => setCode(e.target.value)} inputMode="numeric" className={`${inputCls} w-[140px] font-mono`} /><Err m={errs.code} /></label>
              <button type="button" className="btn btn-secondary btn-sm" onClick={async () => {
                setErrs({});
                try { const r = await ops.twoFactor("recovery", { code }); setCodes(r.recovery_codes ?? []); setCode(""); }
                catch (e) { setErrs({ code: e instanceof ApiError ? e.fields.code || e.message : "Couldn't do that." }); }
              }}>New recovery codes</button>
            </div>
            {!admin.require_2fa && (
              <div className="flex flex-wrap items-end gap-2 border-t border-slate-100 pt-3">
                <label className={field}>Password to turn off<input type="password" value={pw} onChange={(e) => setPw(e.target.value)} className={inputCls} /><Err m={errs.password} /></label>
                <button type="button" className="btn btn-sm border border-red-200 bg-white text-red-700" onClick={() => save(() => ops.twoFactor("disable", { password: pw }), "Two-factor turned off", setErrs)}>Turn off</button>
              </div>
            )}
            {admin.require_2fa && <p className="text-[12px] text-slate">Required for your account, so it can't be turned off.</p>}
          </div>
        ) : setup ? (
          <div className="flex flex-wrap gap-5">
            <img src={setup.qr} alt="QR code for your authenticator app" width={180} height={180} className="size-[180px] rounded-lg border border-line" />
            <div className="flex min-w-[240px] flex-1 flex-col gap-2 text-[13px]">
              <p><strong>1.</strong> Scan the code with an authenticator app (1Password, Google Authenticator, Authy).</p>
              <p className="text-slate">Can't scan? Enter this key: <code className="break-all rounded bg-slate-100 px-1 font-mono">{setup.secret}</code></p>
              <p><strong>2.</strong> Enter the 6-digit code it shows.</p>
              <div className="flex items-end gap-2">
                <input autoFocus value={code} onChange={(e) => setCode(e.target.value)} inputMode="numeric" aria-label="6-digit code" className={`${inputCls} w-[140px] font-mono tracking-[0.2em]`} />
                <button type="button" className="btn btn-primary btn-sm" onClick={confirm}>Turn on</button>
              </div>
              <Err m={errs.code} />
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-start gap-2 text-[13px]">
            <p>Protect the console with a code from your phone at every sign-in.</p>
            <button type="button" className="btn btn-primary btn-sm" onClick={start}>Set up two-factor</button>
            <Err m={errs.code} />
          </div>
        )}
    </Panel>
  );
}

function Sessions() {
  const save = useSaver();
  const { data, reload } = useLoad("ops-sessions", ops.sessions);
  const [rows, setRows] = useState<typeof data>(null);
  const d = rows ?? data;
  return (
    <Panel title="Active sessions" pad={false}>
      {!d ? <Loading rows={2} /> : d.sessions.map((s) => (
        <div key={s.id} className="flex flex-wrap items-center gap-3 border-b border-slate-100 px-4 py-2.5 text-[13px] last:border-0">
          <span className="min-w-0 flex-1"><strong>{device(s.device)}</strong>{s.current && <Badge tone="green">this device</Badge>}
            <span className="block text-[12px] text-slate">{s.ip ?? "unknown IP"} · signed in {when(s.created)} · active {ago(s.last_seen)}</span></span>
          {!s.current && <button type="button" className="font-semibold text-red-700" onClick={() => save(async () => { setRows(await ops.revokeSession(s.id)); reload(); }, "Signed out that session")}>Sign out</button>}
        </div>
      ))}
    </Panel>
  );
}

function Prefs({ admin }: { admin: Admin }) {
  const save = useSaver();
  const p = admin.prefs;
  const set = (k: string, v: unknown) => save(() => ops.profile({ prefs: { [k]: v } }), "Saved");
  const Row = ({ label, sub, children }: { label: string; sub?: string; children: ReactNode }) => (
    <div className="flex items-center justify-between gap-3 border-b border-slate-100 py-2.5 last:border-0">
      <span className="text-[13px]"><span className="block font-semibold">{label}</span>{sub && <span className="text-[12px] text-slate">{sub}</span>}</span>{children}
    </div>
  );
  return (
    <Panel title="Preferences">
      <Row label="Timezone" sub="For how you read dates"><select value={p.timezone} onChange={(e) => set("timezone", e.target.value)} className={inputCls}>{ZONES.map((z) => <option key={z}>{z}</option>)}</select></Row>
      <Row label="Default date range" sub="Analytics opens with this"><select value={p.range} onChange={(e) => set("range", e.target.value)} className={inputCls}><option value="7">7 days</option><option value="30">30 days</option><option value="90">90 days</option></select></Row>
      <Row label="Table density"><select value={p.density} onChange={(e) => set("density", e.target.value)} className={inputCls}><option value="compact">Compact</option><option value="comfortable">Comfortable</option></select></Row>
      <Row label="Email me about high-risk actions" sub="Deletions, privacy reveals, admin changes, failed sign-ins, maintenance mode"><Toggle checked={p.alert_risk} label="High-risk alerts" onChange={(v) => set("alert_risk", v)} /></Row>
    </Panel>
  );
}
