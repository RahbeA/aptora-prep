import { Check, Copy, Lock, LogOut, Minus, RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router";
import { AppShell } from "../../components/app/AppShell";
import { CardSkeleton, Dialog, ErrorState, useToast } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { Card, PrivacyCard, SignInCard, ToggleRow } from "../app/Account";
import { accountApi, savePrefs, usePrefs } from "../../lib/account";
import { ApiError } from "../../lib/api";
import { auth, updateUser, useAuth, type Prefs } from "../../lib/auth";
import { useLoad } from "../../lib/courses";
import { billingApi, priceLabel } from "../../lib/billing";
import { familyApi, inviteUrl, SHARE_LABELS, shortDate, showCode, type Link as FamilyLink, type ParentCode, type ShareKey } from "../../lib/family";
import { paths } from "../../routes";

export default function ParentSettings() {
  useTitle("Settings");
  return (
    <AppShell role="parent">
      <div className="flex max-w-[860px] flex-col gap-4">
        <h1 className="text-[34px] font-extrabold tracking-[-0.025em]">Settings</h1>
        <Body />
      </div>
    </AppShell>
  );
}

function Body() {
  const { hash } = useLocation();
  const { data, error, reload } = useLoad("family-links", familyApi.links);
  const [links, setLinks] = useState<FamilyLink[] | null>(null);
  const list = links ?? data?.links ?? null;
  useEffect(() => {
    if (!hash || !list) return;
    const t = setTimeout(() => document.getElementById(hash.slice(1))?.scrollIntoView({ block: "start" }), 100);
    return () => clearTimeout(t);
  }, [hash, !!list]); // eslint-disable-line react-hooks/exhaustive-deps

  const replace = (l: FamilyLink) => setLinks((list ?? []).map((x) => (x.id === l.id ? l : x)));
  const drop = (id: number) => setLinks((list ?? []).filter((x) => x.id !== id));

  return (
    <>
      <AccountCard />
      <SignInCard />
      {error ? <ErrorState title="Couldn't load connected students" onRetry={reload} /> : !list ? <CardSkeleton /> : (
        <>
          <StudentsCard links={list} replace={replace} drop={drop} />
          <CodeCard />
          <PermissionsCard links={list.filter((l) => l.status === "active")} replace={replace} />
        </>
      )}
      <NotificationsCard />
      <ParentBillingCard />
      <PrivacyCard deletes="your parent account, your notification settings and your connections to students"
        note="Your students keep their own accounts and progress. They'll no longer be connected to you. Any Pro subscription you pay for is canceled straight away, so you won't be charged for it again, and that student goes back to the free plan (we email them)." />
      <SignOut />
    </>
  );
}

function AccountCard() {
  const { user } = useAuth();
  const toast = useToast();
  const nav = useNavigate();
  const [name, setName] = useState(user?.name || user?.first_name || "");
  const [email, setEmail] = useState(user?.email ?? "");
  const [pw, setPw] = useState("");
  const [errs, setErrs] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const changed = !!user && email.trim().toLowerCase() !== user.email.toLowerCase();
  const save = async () => {
    setBusy(true);
    setErrs({});
    try {
      const r = await accountApi.save({ name, ...(changed ? { email: email.trim(), password: pw } : {}) });
      updateUser(r.user);
      if (r.verify) {
        toast.show({ tone: "dark", text: `We sent a code to ${r.user.email}. Enter it to finish the change.` });
        nav(paths.verify);
        return;
      }
      setPw("");
      toast.show({ tone: "dark", text: "Account saved" });
    } catch (e) {
      setErrs(e instanceof ApiError ? e.fields : {});
      if (!(e instanceof ApiError) || !Object.keys(e.fields).length) toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't save. Try again." });
    } finally {
      setBusy(false);
    }
  };
  const lbl = "flex flex-[1_1_220px] flex-col gap-1.5 text-[13px] font-semibold";
  const err = (k: string) => errs[k] && <span role="alert" className="text-xs font-medium text-red-600">{errs[k]}</span>;
  return (
    <Card title="Account">
      <div className="flex flex-wrap gap-3">
        <label className={lbl}>Name<input className="input h-11" value={name} autoComplete="name" aria-invalid={!!errs.name} onChange={(e) => setName(e.target.value)} />{err("name")}</label>
        <label className={lbl}>Email<input className="input h-11" type="email" value={email} autoComplete="email" aria-invalid={!!errs.email} onChange={(e) => setEmail(e.target.value)} />{err("email")}</label>
        {changed && <label className={lbl}>Current password<input className="input h-11" type="password" value={pw} autoComplete="current-password" aria-invalid={!!errs.password} onChange={(e) => setPw(e.target.value)} />{err("password")}</label>}
      </div>
      <button type="button" onClick={save} disabled={busy} aria-busy={busy} className="btn btn-primary btn-sm self-start">Save</button>
    </Card>
  );
}

function StudentsCard({ links, replace, drop }: { links: FamilyLink[]; replace: (l: FamilyLink) => void; drop: (id: number) => void }) {
  const toast = useToast();
  const [busy, setBusy] = useState(0);
  const [removing, setRemoving] = useState<FamilyLink | null>(null);
  const run = async (id: number, fn: () => Promise<unknown>, msg: string) => {
    setBusy(id);
    try {
      await fn();
      toast.show({ tone: "dark", text: msg });
    } catch (e) {
      toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't do that. Try again." });
    } finally {
      setBusy(0);
    }
  };
  const ini = (l: FamilyLink) => l.student?.initials ?? l.name.split(/\s+/).map((w) => w[0]).join("").slice(0, 2).toUpperCase();

  return (
    <Card title={<span className="flex items-center justify-between gap-3">Connected students<Link to={paths.parentOnboarding} className="font-sans text-[13px] font-semibold">Invite a student</Link></span>} id="students">
      {!links.length && <p className="text-sm text-slate">No students yet. Invite your student by email, or give them your parent code or invite link below.</p>}
      {links.map((l) => {
        const active = l.status === "active";
        const badge = active ? ["Connected", "bg-green-50 text-green-700"] : l.status === "pending" ? ["Pending", "bg-[#fffaf0] text-amber-700"] : l.status === "expired" ? ["Expired", "bg-slate-100 text-slate-600"] : ["Declined", "bg-red-50 text-red-700"];
        const sharing = Object.values(l.share).filter(Boolean).length;
        const sub = active ? `Connected ${l.responded ? shortDate(l.responded) : ""} · shares ${sharing} of 5 categories`
          : l.status === "declined" ? `Declined ${l.responded ? shortDate(l.responded) : ""} · ${l.email}`
            : `Invite sent ${shortDate(l.sent)} to ${l.email} · ${l.status === "expired" ? "expired" : `expires ${shortDate(l.expires)}`}`;
        return (
          <div key={l.id} className={`flex flex-wrap items-center gap-3 rounded-xl p-3 ${active ? "border border-line" : "border-[1.5px] border-dashed border-slate-300"}`}>
            <span className={`grid size-10 place-items-center rounded-full font-bold ${active ? "bg-[#dbe8fe] text-blue-deep" : "bg-slate-100 text-slate"}`}>{ini(l)}</span>
            <span className="min-w-0 flex-[1_1_200px]">
              <span className="block font-semibold">{l.student?.full_name ?? l.name}</span>
              <span className="text-xs text-slate">{sub}</span>
            </span>
            <span className={`rounded-[7px] px-2 py-1 text-xs font-bold ${badge[1]}`}>{badge[0]}</span>
            {active && <button type="button" onClick={() => setRemoving(l)} className="cursor-pointer text-[13px] font-semibold text-red-700">Remove</button>}
            {(l.status === "pending" || l.status === "expired") && (
              <>
                <button type="button" disabled={busy === l.id} onClick={() => run(l.id, async () => replace((await familyApi.resend(l.id)).link), "Invite sent again")} className="cursor-pointer text-[13px] font-semibold text-blue-deep">Resend</button>
                <button type="button" disabled={busy === l.id} onClick={() => run(l.id, async () => { await familyApi.cancel(l.id); drop(l.id); }, "Invite cancelled")} className="cursor-pointer text-[13px] font-semibold text-red-700">Cancel invite</button>
              </>
            )}
            {l.status === "declined" && <Link to={paths.parentOnboarding} className="text-[13px] font-semibold">Invite again</Link>}
          </div>
        );
      })}
      <Dialog open={!!removing} title={`Stop following ${removing?.student?.name ?? ""}?`} onClose={() => setRemoving(null)}
        actions={<>
          <button type="button" onClick={() => setRemoving(null)} className="btn btn-secondary btn-sm">Keep</button>
          <button type="button" onClick={async () => { const l = removing!; setRemoving(null); await run(l.id, async () => { await familyApi.remove(l.id); drop(l.id); }, "Student removed"); }} className="btn btn-danger btn-sm">Remove</button>
        </>}>
        You'll stop seeing {removing?.student?.name}'s progress and reports. {removing?.student?.name} gets a notification. To reconnect, send a new invite. Removing them doesn't cancel a Pro subscription you pay for: it keeps going until you cancel it under Subscription.
      </Dialog>
    </Card>
  );
}

function CodeCard() {
  const toast = useToast();
  const { data, error, reload } = useLoad("family-code", familyApi.code);
  const [fresh, setFresh] = useState<ParentCode | null>(null);
  const [confirm, setConfirm] = useState(false);
  const [busy, setBusy] = useState(false);
  const c = fresh ?? data;
  const copy = async (text: string, what: string) => {
    try {
      await navigator.clipboard.writeText(text);
      toast.show({ tone: "dark", text: `${what} copied` });
    } catch {
      toast.show({ tone: "dark", text: `Couldn't copy. Select the ${what.toLowerCase()} and copy it yourself.` });
    }
  };
  const rotate = async () => {
    setConfirm(false);
    setBusy(true);
    try {
      setFresh(await familyApi.newCode());
      toast.show({ tone: "dark", text: "New code made. The old code and links no longer work." });
    } catch (e) {
      toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't make a new code. Try again." });
    } finally {
      setBusy(false);
    }
  };
  return (
    <Card title="Parent code and invite link" id="code">
      <p className="text-sm leading-relaxed text-slate-600">Your student enters this code in their Aptora settings, or opens your invite link. They choose what to share, and you're connected once they accept.</p>
      {error ? <p className="text-sm text-slate">Couldn't load your code. <button type="button" onClick={reload} className="cursor-pointer font-semibold text-blue-deep">Try again</button></p>
        : !c ? <div className="h-16 animate-pulse rounded-xl bg-slate-100" /> : (
          <>
            <div className="flex flex-wrap items-center gap-3">
              <span data-testid="parent-code" aria-label={`Parent code ${c.code.split("").join(" ")}`} className="rounded-xl border border-line bg-slate-50 px-4 py-2 font-mono text-[26px] font-bold tracking-[0.14em] text-navy">{showCode(c.code)}</span>
              <button type="button" onClick={() => copy(c.code, "Code")} className="btn btn-secondary btn-sm"><Copy className="size-4" aria-hidden="true" />Copy code</button>
              <button type="button" onClick={() => copy(inviteUrl(c.token), "Invite link")} className="btn btn-secondary btn-sm"><Copy className="size-4" aria-hidden="true" />Copy invite link</button>
            </div>
            <p className="text-xs text-slate">Invite links work for {c.days} days. Share them only with your student.</p>
            <button type="button" disabled={busy} onClick={() => setConfirm(true)} className="flex cursor-pointer items-center gap-1.5 self-start text-[13px] font-semibold text-blue-deep">
              <RefreshCw className="size-3.5" aria-hidden="true" />Make a new code
            </button>
          </>
        )}
      <Dialog open={confirm} title="Make a new code?" onClose={() => setConfirm(false)}
        actions={<>
          <button type="button" onClick={() => setConfirm(false)} className="btn btn-secondary btn-sm">Keep this code</button>
          <button type="button" onClick={rotate} className="btn btn-primary btn-sm">Make a new code</button>
        </>}>
        Your current code and every invite link you've shared will stop working. Students already connected stay connected.
      </Dialog>
    </Card>
  );
}

function PermissionsCard({ links, replace }: { links: FamilyLink[]; replace: (l: FamilyLink) => void }) {
  const toast = useToast();
  if (!links.length) return null;
  const ask = async (l: FamilyLink) => {
    try {
      replace((await familyApi.ask(l.id)).link);
      toast.show({ tone: "dark", text: `Request sent to ${l.student?.name}` });
    } catch (e) {
      toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't send the request." });
    }
  };
  return (
    <Card title="Privacy and permissions">
      {links.map((l) => {
        const name = l.student?.name ?? l.name;
        const off = (Object.keys(SHARE_LABELS) as ShareKey[]).filter((k) => !l.share[k]);
        const askedRecently = !!l.asked && Date.now() - new Date(l.asked).getTime() < 7 * 86400000;
        return (
          <div key={l.id} className="flex flex-col gap-2.5 border-b border-slate-100 pb-4 last:border-0 last:pb-0">
            <p className="text-sm leading-relaxed text-slate-600">Students decide what you can see. {name} currently shares:</p>
            <div className="grid grid-cols-[repeat(auto-fit,minmax(220px,1fr))] gap-2 text-sm">
              {(Object.keys(SHARE_LABELS) as ShareKey[]).map((k) => l.share[k]
                ? <span key={k} className="flex items-center gap-2"><Check className="size-4 text-green-600" aria-hidden="true" />{SHARE_LABELS[k]}</span>
                : <span key={k} className="flex items-center gap-2 text-slate-400"><Minus className="size-4" aria-hidden="true" />{SHARE_LABELS[k]} (off)</span>)}
              <span className="flex items-center gap-2 text-slate-400"><Lock className="size-4" aria-hidden="true" />Notes and answers (never)</span>
            </div>
            {off.length > 0 && (
              <button type="button" disabled={askedRecently} onClick={() => ask(l)}
                className="mt-1 cursor-pointer self-start rounded-[10px] border border-line bg-white px-3 py-2 text-[13px] font-semibold text-navy disabled:cursor-default disabled:text-slate-400">
                {askedRecently ? "Request sent" : `Ask ${name} to share more`}
              </button>
            )}
          </div>
        );
      })}
    </Card>
  );
}

function NotificationsCard() {
  const prefs = usePrefs();
  const toast = useToast();
  const toggle = (k: keyof Prefs) => async (v: boolean) => {
    try {
      await savePrefs({ [k]: v });
    } catch {
      toast.show({ tone: "dark", text: "Couldn't save that setting." });
    }
  };
  return (
    <Card title="Notifications" id="notifications">
      <div>
        <ToggleRow title="Weekly report email" desc="Sundays" checked={prefs.n_weekly ?? true} onChange={toggle("n_weekly")} />
        <ToggleRow title="Monthly report email" desc="On the 1st" checked={prefs.n_monthly ?? false} onChange={toggle("n_monthly")} />
        <ToggleRow title="Streak broken" desc="When a connected student misses 2 days in a row (needs study time shared)" checked={prefs.n_streak_broken ?? false} onChange={toggle("n_streak_broken")} />
        <ToggleRow title="Practice test completed" desc="With the new practice range (needs test results shared)" checked={prefs.n_test_done ?? true} onChange={toggle("n_test_done")} />
      </div>
    </Card>
  );
}

function SignOut() {
  const nav = useNavigate();
  const [busy, setBusy] = useState(false);
  return (
    <button type="button" disabled={busy} aria-busy={busy} onClick={async () => { setBusy(true); await auth.logout().catch(() => {}); nav(paths.login); }}
      className="btn btn-secondary self-start"><LogOut className="size-4" aria-hidden="true" />Sign out</button>
  );
}

/** B2: parent accounts are free; this shows the students whose Pro this parent pays for. */
function ParentBillingCard() {
  const toast = useToast();
  const { data } = useLoad("billing", billingApi.status);
  const [busy, setBusy] = useState(false);
  const paying = data?.paying_for ?? [];
  const date = (iso: string | null) => (iso ? new Date(iso).toLocaleDateString("en-US", { month: "long", day: "numeric" }) : "");
  const manage = async () => {
    setBusy(true);
    try {
      window.location.assign((await billingApi.portal()).url);
    } catch (e) {
      toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't open billing. Try again." });
      setBusy(false);
    }
  };
  return (
    <Card title="Subscription" id="subscription">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <p className="text-sm text-slate-600"><strong className="text-navy">Parent accounts are free.</strong>{" "}
          {paying.length ? "" : "Your student can send you a link to pay for their Pro."}</p>
        {!paying.length && <Link to={paths.pricing} className="btn btn-secondary btn-sm">See plans</Link>}
      </div>
      {paying.map((p, i) => (
        <p key={i} className="text-sm text-slate-600" data-testid="paying-for">
          <strong className="text-navy">{p.name}: Pro{p.price ? `, ${priceLabel(p.price)}` : ""}.</strong>{" "}
          {!p.active ? "Ended." : p.cancel_at_period_end ? `Cancelled. Pro stays on until ${date(p.current_period_end)}.` : p.current_period_end ? `Renews ${date(p.current_period_end)}.` : ""}
        </p>
      ))}
      {data?.can_manage && <button type="button" disabled={busy} onClick={manage} className="btn btn-secondary btn-sm self-start">Manage subscription</button>}
    </Card>
  );
}
