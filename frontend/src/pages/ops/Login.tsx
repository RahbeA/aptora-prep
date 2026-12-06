import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router";
import { LogoMark } from "../../components/Logo";
import { ApiError } from "../../lib/api";
import { ops, setAdmin } from "../../lib/ops";

function Frame({ title, children }: { title: string; children: React.ReactNode }) {
  useEffect(() => {
    document.title = `${title} · Aptora Admin`;
  }, [title]);
  return (
    <div className="grid min-h-svh place-items-center bg-navy bg-[radial-gradient(rgba(147,197,253,0.12)_1.5px,transparent_1.5px)] bg-size-[22px_22px] px-4">
      <main id="main" className="w-full max-w-[400px] rounded-[20px] bg-white p-7 shadow-2xl">
        <div className="mb-5 flex items-center gap-2">
          <LogoMark className="h-6 w-auto text-blue" />
          <span className="font-display text-xl font-bold">Aptora</span>
          <span className="rounded-md bg-navy px-1.5 py-0.5 text-[11px] font-semibold text-white">Admin</span>
        </div>
        <h1 className="mb-4 text-2xl font-extrabold">{title}</h1>
        {children}
      </main>
    </div>
  );
}

const lbl = "flex flex-col gap-1.5 text-[13px] font-semibold";

export function OpsLogin() {
  const [params] = useSearchParams();
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [code, setCode] = useState("");
  const [needCode, setNeedCode] = useState(false);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setErr("");
    try {
      const r = await ops.login(email, password, needCode ? code : undefined);
      if (r.needs_code && !r.admin) {
        setNeedCode(true);
        return;
      }
      setAdmin(r.admin!);
      const next = params.get("next");
      nav(r.admin!.needs_2fa_setup ? "/ops/settings#two-factor" : next && next.startsWith("/ops") ? next : "/ops/analytics", { replace: true });
    } catch (ex) {
      setErr(ex instanceof ApiError ? ex.message : "Couldn't sign in.");
    } finally {
      setBusy(false);
    }
  };
  return (
    <Frame title={needCode ? "Enter your code" : "Sign in"}>
      <form onSubmit={submit} className="flex flex-col gap-3.5" noValidate>
        {!needCode ? (
          <>
            <label className={lbl}>Email<input type="email" autoComplete="username" required value={email} onChange={(e) => setEmail(e.target.value)} className="input h-11" /></label>
            <label className={lbl}>Password<input type="password" autoComplete="current-password" required value={password} onChange={(e) => setPassword(e.target.value)} className="input h-11" /></label>
          </>
        ) : (
          <label className={lbl}>6-digit code from your authenticator app, or a recovery code
            <input autoFocus inputMode="text" autoComplete="one-time-code" value={code} onChange={(e) => setCode(e.target.value)} className="input h-11 font-mono tracking-[0.2em]" />
          </label>
        )}
        {err && <p role="alert" className="text-[13px] font-medium text-red-600">{err}</p>}
        <button type="submit" disabled={busy} aria-busy={busy} className="btn btn-primary mt-1">{busy ? "Signing in…" : needCode ? "Verify" : "Sign in"}</button>
        <p className="text-xs text-slate">This console is for Aptora admins only. Every sign-in is recorded in the audit log.</p>
      </form>
    </Frame>
  );
}

export function OpsAccept() {
  const [params] = useSearchParams();
  const token = params.get("token") ?? "";
  const nav = useNavigate();
  const [info, setInfo] = useState<{ email: string; role: string } | null>(null);
  const [bad, setBad] = useState("");
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [errs, setErrs] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    ops.invite(token).then(setInfo).catch((e) => setBad(e instanceof ApiError ? e.message : "This invite link doesn't work."));
  }, [token]);
  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setErrs({});
    try {
      const r = await ops.acceptInvite(token, name, password);
      setAdmin(r.admin);
      nav("/ops/settings#two-factor", { replace: true });
    } catch (ex) {
      setErrs(ex instanceof ApiError ? { ...ex.fields, detail: Object.keys(ex.fields).length ? "" : ex.message } : { detail: "Couldn't create the account." });
    } finally {
      setBusy(false);
    }
  };
  if (bad) return <Frame title="Invite unavailable"><p className="text-slate">{bad}</p></Frame>;
  if (!info) return <Frame title="Checking your invite…"><div className="h-20 animate-pulse rounded-xl bg-slate-100" /></Frame>;
  return (
    <Frame title="Set up your admin account">
      <form onSubmit={submit} className="flex flex-col gap-3.5" noValidate>
        <p className="text-sm text-slate">You're joining as <strong className="capitalize text-navy">{info.role}</strong> with <strong className="text-navy">{info.email}</strong>. You'll set up two-factor sign-in next.</p>
        <label className={lbl}>Your name<input value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" className="input h-11" />{errs.name && <span className="text-xs text-red-600">{errs.name}</span>}</label>
        <label className={lbl}>Password<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="new-password" className="input h-11" />{errs.password && <span className="text-xs text-red-600">{errs.password}</span>}</label>
        {errs.detail && <p role="alert" className="text-[13px] text-red-600">{errs.detail}</p>}
        <button type="submit" disabled={busy} className="btn btn-primary">{busy ? "Creating…" : "Create account"}</button>
      </form>
    </Frame>
  );
}
