import {
  Activity, BarChart3, ClipboardCheck, ClipboardList, Database, FileText, Flag, LogOut, Menu, Search, Settings, ShieldCheck, SlidersHorizontal, Users, X, type LucideIcon,
} from "lucide-react";
import { useEffect, useRef, useState, type ReactNode } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router";
import { Ace } from "../Ace";
import { LogoMark } from "../Logo";
import { Dialog } from "../ds/feedback";
import { ops, setAdmin, useAdmin, type Admin } from "../../lib/ops";

export const NAV: { label: string; to: string; Icon: LucideIcon }[] = [
  { label: "Analytics", to: "/ops/analytics", Icon: BarChart3 },
  { label: "Events", to: "/ops/events", Icon: Activity },
  { label: "Database", to: "/ops/database", Icon: Database },
  { label: "Content", to: "/ops/content", Icon: FileText },
  { label: "Publish queue", to: "/ops/publish", Icon: ClipboardCheck },
  { label: "Item stats", to: "/ops/item-stats", Icon: Flag },
  { label: "Test forms", to: "/ops/forms", Icon: ClipboardList },
  { label: "Audit log", to: "/ops/audit", Icon: ShieldCheck },
  { label: "Control", to: "/ops/control", Icon: SlidersHorizontal },
  { label: "Admins", to: "/ops/admins", Icon: Users },
  { label: "Settings", to: "/ops/settings", Icon: Settings },
];

export const initials = (a: { name: string; email: string }) => (a.name.split(/\s+/).map((w) => w[0]).join("").slice(0, 2) || a.email[0]).toUpperCase();

/** Every console page: checks the admin session, then renders the sidebar + top bar layout. */
export function OpsShell({ title, actions, children, wide }: { title: string; actions?: ReactNode; children: ReactNode; wide?: boolean }) {
  const { admin, loaded } = useAdmin();
  const { pathname, search } = useLocation();
  useEffect(() => {
    document.title = `${title} · Aptora Admin`;
  }, [title]);
  if (!loaded) return <div className="min-h-svh bg-canvas" />;
  if (!admin) return <Navigate to={`/ops/login?next=${encodeURIComponent(pathname + search)}`} replace />;
  if (admin.needs_2fa_setup && pathname !== "/ops/settings") return <Navigate to="/ops/settings#two-factor" replace />;
  return <Layout admin={admin} title={title} actions={actions} wide={wide}>{children}</Layout>;
}

function EnvBadge({ env }: { env: string }) {
  const cls = env === "production" ? "bg-red-600 text-white" : env === "staging" ? "bg-amber-500 text-navy" : "bg-slate-200 text-slate-700";
  return <span className={`rounded-md px-2 py-0.5 text-[11px] font-bold uppercase tracking-[0.06em] ${cls}`} title="Environment">{env}</span>;
}

function Layout({ admin, title, actions, wide, children }: { admin: Admin; title: string; actions?: ReactNode; wide?: boolean; children: ReactNode }) {
  const { pathname } = useLocation();
  const nav = useNavigate();
  const [open, setOpen] = useState(false);
  const [palette, setPalette] = useState(false);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setPalette(true);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);
  useEffect(() => setOpen(false), [pathname]);
  const signOut = async () => {
    await ops.logout().catch(() => {});
    setAdmin(null);
    nav("/ops/login");
  };
  const density = admin.prefs.density === "comfortable" ? "" : "ops-compact";

  const sidebar = (
    <div className="flex h-full flex-col gap-1 p-3">
      <Link to="/ops/analytics" className="mb-4 flex items-center gap-2 px-2 pt-2">
        <LogoMark className="h-[24px] w-auto text-blue" />
        <span className="font-display text-xl font-bold">Aptora</span>
        <span className="rounded-md bg-navy px-1.5 py-0.5 text-[11px] font-semibold text-white">Admin</span>
      </Link>
      {NAV.map(({ label, to, Icon }) => {
        const on = pathname === to || pathname.startsWith(`${to}/`);
        return (
          <Link key={to} to={to} aria-current={on ? "page" : undefined}
            className={`flex items-center gap-2.5 rounded-[10px] px-3 py-2 text-sm font-semibold ${on ? "bg-sky text-blue-deep" : "text-slate-600 hover:bg-slate-100 hover:text-navy"}`}>
            <Icon className="size-[17px]" aria-hidden="true" />{label}
          </Link>
        );
      })}
      <div className="mt-auto flex items-center gap-2.5 border-t border-line px-1.5 pt-3">
        <span className="grid size-8 shrink-0 place-items-center rounded-full text-xs font-bold text-white" style={{ background: admin.color }}>{initials(admin)}</span>
        <span className="min-w-0 flex-1">
          <span className="block truncate text-[13px] font-semibold">{admin.name}</span>
          <span className="block text-[11px] capitalize text-slate">{admin.role}</span>
        </span>
        <button type="button" onClick={signOut} aria-label="Sign out" className="cursor-pointer rounded-md p-1.5 text-slate hover:bg-slate-100 hover:text-navy"><LogOut className="size-4" /></button>
      </div>
    </div>
  );

  return (
    <div className={`flex min-h-svh bg-canvas text-navy ${density}`}>
      <aside className="sticky top-0 hidden h-svh w-[220px] shrink-0 border-r border-line bg-white min-[960px]:block">{sidebar}</aside>
      {open && (
        <div className="fixed inset-0 z-50 min-[960px]:hidden" role="dialog" aria-modal="true" aria-label="Menu">
          <button type="button" aria-label="Close menu" className="absolute inset-0 bg-navy/40" onClick={() => setOpen(false)} />
          <aside className="absolute inset-y-0 left-0 w-[260px] bg-white shadow-xl">{sidebar}</aside>
        </div>
      )}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-14 items-center gap-3 border-b border-line bg-white/95 px-4 backdrop-blur">
          <button type="button" onClick={() => setOpen(true)} aria-label="Open menu" className="cursor-pointer rounded-md p-1.5 text-slate min-[960px]:hidden"><Menu className="size-5" /></button>
          <EnvBadge env={admin.env} />
          <button type="button" onClick={() => setPalette(true)}
            className="ml-auto flex h-9 w-full min-w-0 max-w-[420px] cursor-pointer items-center gap-2 rounded-[10px] border border-line bg-slate-50 px-3 text-left text-[13px] text-slate hover:border-slate-300">
            <Search className="size-4 shrink-0" aria-hidden="true" /><span className="flex-1 truncate">Search users, content, audit…</span>
            <kbd className="hidden rounded border border-line bg-white px-1.5 text-[11px] font-semibold sm:inline">⌘K</kbd>
          </button>
        </header>
        <main id="main" className={`mx-auto flex w-full flex-col gap-4 px-[clamp(14px,2.5vw,32px)] pb-16 pt-5 ${wide ? "max-w-[1600px]" : "max-w-[1320px]"}`}>
          <div className="flex flex-wrap items-end justify-between gap-3">
            <h1 className="text-[26px] font-extrabold tracking-[-0.02em]">{title}</h1>
            {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
          </div>
          {children}
        </main>
      </div>
      {palette && <Palette onClose={() => setPalette(false)} />}
    </div>
  );
}

function Palette({ onClose }: { onClose: () => void }) {
  const [q, setQ] = useState("");
  const [res, setRes] = useState<{ type: string; label: string; meta: string; to: string }[]>([]);
  const [i, setI] = useState(0);
  const nav = useNavigate();
  useEffect(() => {
    if (q.trim().length < 2) return setRes([]);
    const t = setTimeout(() => ops.search(q.trim()).then((r) => { setRes(r.results); setI(0); }).catch(() => {}), 180);
    return () => clearTimeout(t);
  }, [q]);
  const pages = NAV.filter((n) => !q || n.label.toLowerCase().includes(q.toLowerCase())).map((n) => ({ type: "page", label: n.label, meta: "Page", to: n.to }));
  const all = [...(q.trim().length >= 2 ? res : []), ...pages];
  const go = (to: string) => {
    onClose();
    nav(to);
  };
  return (
    <div className="fixed inset-0 z-[70] flex items-start justify-center bg-navy/40 px-4 pt-[12vh]" onMouseDown={onClose}>
      <div role="dialog" aria-modal="true" aria-label="Search" className="w-full max-w-[600px] overflow-hidden rounded-2xl bg-white shadow-2xl" onMouseDown={(e) => e.stopPropagation()}>
        <label className="flex items-center gap-2.5 border-b border-line px-4">
          <Search className="size-5 text-slate" aria-hidden="true" />
          <input autoFocus value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search users, content, audit entries…" aria-label="Search"
            onKeyDown={(e) => {
              if (e.key === "Escape") onClose();
              if (e.key === "ArrowDown") { e.preventDefault(); setI((x) => Math.min(all.length - 1, x + 1)); }
              if (e.key === "ArrowUp") { e.preventDefault(); setI((x) => Math.max(0, x - 1)); }
              if (e.key === "Enter" && all[i]) go(all[i].to);
            }}
            className="h-14 flex-1 bg-transparent text-base outline-none" />
          <button type="button" onClick={onClose} aria-label="Close" className="cursor-pointer text-slate"><X className="size-4" /></button>
        </label>
        <ul className="max-h-[50vh] overflow-y-auto p-2" role="listbox">
          {all.map((r, k) => (
            <li key={r.to + k}>
              <button type="button" onMouseEnter={() => setI(k)} onClick={() => go(r.to)} role="option" aria-selected={k === i}
                className={`flex w-full cursor-pointer items-center gap-3 rounded-lg px-3 py-2 text-left ${k === i ? "bg-sky" : ""}`}>
                <Badge tone={r.type === "user" ? "blue" : r.type === "audit" ? "amber" : r.type === "content" ? "green" : "gray"}>{r.type}</Badge>
                <span className="min-w-0 flex-1"><span className="block truncate text-sm font-semibold">{r.label}</span><span className="block truncate text-xs text-slate">{r.meta}</span></span>
              </button>
            </li>
          ))}
          {q.trim().length >= 2 && !res.length && <li className="px-3 py-2 text-sm text-slate">No users, content or audit entries match.</li>}
        </ul>
      </div>
    </div>
  );
}

export function Panel({ title, actions, children, className = "", pad = true }: { title?: ReactNode; actions?: ReactNode; children: ReactNode; className?: string; pad?: boolean }) {
  return (
    <section className={`flex min-w-0 flex-col rounded-2xl border border-line bg-white ${className}`}>
      {(title || actions) && (
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 px-4 py-3">
          {title && <h2 className="font-sans text-[14px] font-bold">{title}</h2>}
          {actions && <div className="flex items-center gap-2">{actions}</div>}
        </div>
      )}
      <div className={pad ? "p-4" : ""}>{children}</div>
    </section>
  );
}

const TONES = {
  blue: "bg-sky text-blue-deep", green: "bg-green-50 text-green-700", amber: "bg-amber-50 text-amber-700", red: "bg-red-50 text-red-700",
  gray: "bg-slate-100 text-slate-600", navy: "bg-navy text-white",
};
export function Badge({ tone = "gray", children }: { tone?: keyof typeof TONES; children: ReactNode }) {
  return <span className={`inline-flex shrink-0 items-center gap-1 rounded-md px-1.5 py-0.5 text-[11px] font-bold capitalize ${TONES[tone]}`}>{children}</span>;
}

export function Empty({ title, body, action }: { title: string; body?: string; action?: ReactNode }) {
  return (
    <div className="flex flex-col items-center gap-2 px-4 py-10 text-center">
      <Ace mood="curious" skin="official" interactive={false} className="size-12" />
      <p className="font-display text-base font-bold">{title}</p>
      {body && <p className="max-w-[420px] text-[13px] text-slate">{body}</p>}
      {action}
    </div>
  );
}

export function Loading({ rows = 4 }: { rows?: number }) {
  return (
    <div className="flex flex-col gap-2 p-4" aria-busy="true" aria-label="Loading">
      {Array.from({ length: rows }, (_, i) => <div key={i} className="h-5 animate-pulse rounded bg-slate-100" style={{ width: `${90 - i * 12}%` }} />)}
    </div>
  );
}

export function Failed({ message, onRetry }: { message?: string; onRetry?: () => void }) {
  return (
    <div role="alert" className="flex flex-col items-center gap-2 px-4 py-8 text-center">
      <p className="font-display font-bold">Couldn't load this</p>
      <p className="text-[13px] text-slate">{message || "Check your connection and try again."}</p>
      {onRetry && <button type="button" onClick={onRetry} className="btn btn-secondary btn-sm">Try again</button>}
    </div>
  );
}

/**
 * Confirmation that asks for a reason (written to the audit log). Pass `confirmText` (the target's email)
 * to make it destructive: the admin has to type it before the button works.
 */
export function ReasonDialog({ open, title, changes, confirmText, danger, cta, onClose, onConfirm, children }: {
  open: boolean; title: string; changes?: ReactNode; confirmText?: string; danger?: boolean; cta: string; children?: ReactNode;
  onClose: () => void; onConfirm: (reason: string, typed: string) => Promise<unknown>;
}) {
  const [reason, setReason] = useState("");
  const [typed, setTyped] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const first = useRef(true);
  useEffect(() => {
    if (open) {
      setReason("");
      setTyped("");
      setErr("");
      first.current = true;
    }
  }, [open]);
  const ready = reason.trim().length >= 4 && (!confirmText || typed.trim().toLowerCase() === confirmText.toLowerCase());
  const go = async () => {
    setBusy(true);
    setErr("");
    try {
      await onConfirm(reason.trim(), typed.trim());
      onClose();
    } catch (e) {
      setErr(e instanceof Error ? e.message : "That didn't work.");
    } finally {
      setBusy(false);
    }
  };
  return (
    <Dialog open={open} title={title} onClose={onClose}
      actions={<>
        <button type="button" onClick={onClose} className="btn btn-secondary btn-sm">Cancel</button>
        <button type="button" onClick={go} disabled={busy} aria-disabled={!ready}
          className={`btn btn-sm ${danger ? "btn-danger" : "btn-primary"} ${ready ? "" : "pointer-events-none opacity-50"}`}>{busy ? "Working…" : cta}</button>
      </>}>
      <div className="flex flex-col gap-3 text-left">
        {children}
        {changes && <div className="rounded-xl border border-line bg-slate-50 p-3 text-[13px] text-navy">{changes}</div>}
        <label className="flex flex-col gap-1.5 text-[13px] font-semibold text-navy">Reason (saved in the audit log)
          <input autoFocus value={reason} onChange={(e) => setReason(e.target.value)} placeholder="e.g. Support ticket #142" className="input h-10 text-sm" />
        </label>
        {confirmText && (
          <label className="flex flex-col gap-1.5 text-[13px] font-semibold text-navy">Type <span className="font-mono text-red-700">{confirmText}</span> to confirm
            <input value={typed} onChange={(e) => setTyped(e.target.value)} className="input h-10 font-mono text-sm" autoComplete="off" />
          </label>
        )}
        {err && <p role="alert" className="text-[13px] font-medium text-red-600">{err}</p>}
      </div>
    </Dialog>
  );
}

export function Toggle({ checked, onChange, label, disabled }: { checked: boolean; onChange: (v: boolean) => void; label: string; disabled?: boolean }) {
  return (
    <button type="button" role="switch" aria-checked={checked} aria-label={label} disabled={disabled} onClick={() => onChange(!checked)}
      className={`flex h-[24px] w-[42px] shrink-0 cursor-pointer items-center rounded-full p-[3px] disabled:cursor-not-allowed disabled:opacity-50 ${checked ? "justify-end bg-blue-deep" : "justify-start bg-slate-300"}`}>
      <span className="size-[18px] rounded-full bg-white shadow-sm" />
    </button>
  );
}

export const field = "flex flex-col gap-1 text-[12px] font-semibold text-slate-600";
export const inputCls = "h-9 min-w-0 max-w-full rounded-[9px] border border-slate-300 bg-white px-2.5 text-[13px] text-navy outline-none focus:border-blue-deep focus:ring-2 focus:ring-blue/20";
