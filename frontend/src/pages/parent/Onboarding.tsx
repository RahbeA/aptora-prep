import { Circle, CircleCheck, LoaderCircle, Send } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router";
import { Ace } from "../../components/Ace";
import { Guard } from "../../components/app/AppShell";
import { useToast } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { LogoMark } from "../../components/Logo";
import { savePrefs } from "../../lib/account";
import { ApiError } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import { familyApi, type Link as FamilyLink } from "../../lib/family";
import { paths } from "../../routes";
import { FEATURE_TUTOR } from "../../lib/features";

const FREQ = [
  { k: "weekly", t: "Weekly", d: "A short summary every Sunday", prefs: { n_weekly: true, n_monthly: false } },
  { k: "monthly", t: "Monthly", d: "One report on the 1st of each month", prefs: { n_weekly: false, n_monthly: true } },
  { k: "both", t: "Weekly and monthly", d: "Both, useful in the last few months before test day", prefs: { n_weekly: true, n_monthly: true } },
] as const;
const emailOk = (e: string) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e.trim());

export default function ParentOnboarding() {
  useTitle("Connect your student");
  return <Guard role="parent">{() => <Flow />}</Guard>;
}

function Flow() {
  const { user } = useAuth();
  const nav = useNavigate();
  const toast = useToast();
  const [step, setStep] = useState(1);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [tried, setTried] = useState(false);
  const [errs, setErrs] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const [link, setLink] = useState<FamilyLink | null>(null);
  const prefs = user?.prefs;
  const [freq, setFreq] = useState<(typeof FREQ)[number]["k"]>(prefs?.n_monthly ? (prefs?.n_weekly ? "both" : "monthly") : "weekly");

  // Parents adding another student skip the explainer.
  useEffect(() => {
    familyApi.links().then((r) => r.links.length && setStep((s) => (s === 1 ? 2 : s))).catch(() => {});
  }, []);

  // Watch for the student accepting.
  useEffect(() => {
    if (step < 3 || !link || link.status !== "pending") return;
    const t = setInterval(() => familyApi.invite_status(link.id).then((r) => setLink(r.link)).catch(() => {}), 5000);
    return () => clearInterval(t);
  }, [step, link]);

  const send = async () => {
    setTried(true);
    if (!name.trim() || !emailOk(email)) return;
    setBusy(true);
    setErrs({});
    try {
      setLink((await familyApi.invite(name.trim(), email.trim())).link);
      setStep(3);
    } catch (e) {
      if (e instanceof ApiError) {
        setErrs(e.fields);
        if (!Object.keys(e.fields).length) toast.show({ tone: "dark", text: e.message });
      } else toast.show({ tone: "dark", text: "Couldn't send the invite. Try again." });
    } finally {
      setBusy(false);
    }
  };
  const finish = async () => {
    setBusy(true);
    try {
      await savePrefs(FREQ.find((f) => f.k === freq)!.prefs);
    } catch {
      /* settings can be changed later */
    }
    nav(link?.status === "active" ? `${paths.parentDashboard}?s=${link.id}` : paths.parentDashboard);
  };

  const first = name.trim().split(/\s+/)[0] || "your student";
  const accepted = link?.status === "active";
  const sharing = link ? Object.values(link.share).filter(Boolean).length : 0;
  const emailErr = errs.email || (tried && !emailOk(email) ? "Enter a valid email address" : "");
  const nameErr = errs.name || (tried && !name.trim() ? "Enter your student's first name" : "");

  return (
    <div className="flex min-h-svh flex-col bg-canvas">
      <header className="flex h-16 items-center justify-between border-b border-line bg-white px-6">
        <Link to={paths.parentDashboard} className="inline-flex items-center gap-2" aria-label="Aptora parent dashboard">
          <LogoMark className="h-[26px] w-auto text-blue" />
          <span className="font-display text-[22px] font-bold">Aptora</span>
          <span className="rounded-md border border-line px-1.5 py-0.5 text-[11px] font-semibold text-slate">Parent</span>
        </Link>
        <span className="text-[13px] font-medium text-slate">Step {step} of 4</span>
      </header>
      <div className="h-1 bg-line" aria-hidden="true"><div className="h-full bg-blue-deep transition-[width]" style={{ width: `${step * 25}%` }} /></div>
      <main id="main" className="flex flex-1 justify-center px-5 pb-16 pt-12">
        <div className="flex w-full max-w-[600px] flex-col gap-6">
          {step === 1 && (
            <>
              <Ace mood="idle" intro="wave" className="size-20 shrink-0" />
              <h1 className="text-[clamp(28px,4vw,38px)] font-extrabold tracking-[-0.02em]">Welcome{user?.first_name ? `, ${user.first_name}` : ""}. Here's how parent access works.</h1>
              <ol className="flex flex-col gap-2.5">
                {["You invite your student by email.", "Your student accepts from their own account and picks what to share.", `You get a dashboard and a weekly email. ${FEATURE_TUTOR ? "Ask Ace chats, notes" : "Notes"} and answers always stay private.`].map((t, i) => (
                  <li key={i} className="flex gap-3.5 rounded-[14px] border border-line bg-white p-4"><span className="font-display font-extrabold text-blue-deep">{i + 1}</span><span className="leading-relaxed">{t}</span></li>
                ))}
              </ol>
            </>
          )}
          {step === 2 && (
            <>
              <h1 className="text-[clamp(28px,4vw,38px)] font-extrabold tracking-[-0.02em]">Invite your student</h1>
              <form className="flex flex-col gap-3.5 rounded-2xl border border-line bg-white p-[22px]" onSubmit={(e) => { e.preventDefault(); void send(); }} noValidate>
                <label className="flex flex-col gap-1.5 text-sm font-semibold">Student's first name
                  <input value={name} onChange={(e) => { setName(e.target.value); setErrs({}); }} autoComplete="off" aria-invalid={!!nameErr} className="input" />
                  {nameErr && <span role="alert" className="text-[13px] font-medium text-red-600">{nameErr}</span>}
                </label>
                <label className="flex flex-col gap-1.5 text-sm font-semibold">Student's email
                  <input type="email" value={email} onChange={(e) => { setEmail(e.target.value); setErrs({}); }} placeholder="their Aptora account email" autoComplete="off" aria-invalid={!!emailErr} className="input" />
                  {emailErr && <span role="alert" className="text-[13px] font-medium text-red-600">{emailErr}</span>}
                </label>
                <p className="text-[13px] leading-normal text-slate">
                  No Aptora account yet? The email invites them to create one. Students need to be 13 or older to sign up on their own; for a younger student, <Link to={paths.contact} className="font-semibold text-blue-deep">contact us</Link>.
                </p>
                <button type="submit" className="hidden" />
              </form>
            </>
          )}
          {step === 3 && link && (
            <>
              <span className="grid size-16 place-items-center rounded-[18px] bg-[#f0f6ff] text-blue-deep"><Send className="size-[30px]" aria-hidden="true" /></span>
              <h1 className="text-[clamp(28px,4vw,38px)] font-extrabold tracking-[-0.02em]">Invite sent to {link.name}</h1>
              <div className="flex flex-col gap-3.5 rounded-2xl border border-line bg-white p-5" aria-live="polite">
                <div className="flex items-center gap-3"><CircleCheck className="size-5 shrink-0 text-green-600" aria-hidden="true" /><span>Invite emailed to <strong>{link.email}</strong></span></div>
                <div className="flex items-center gap-3">
                  {accepted ? <CircleCheck className="size-5 shrink-0 text-green-600" aria-hidden="true" /> : <LoaderCircle className="size-5 shrink-0 animate-spin text-amber-500" aria-hidden="true" />}
                  <span>{accepted ? `${link.name} accepted and is sharing ${sharing} of 5 categories` : `Waiting for ${link.name} to accept`}</span>
                </div>
                <div className={`flex items-center gap-3 ${accepted ? "" : "text-slate-400"}`}>
                  {accepted ? <CircleCheck className="size-5 shrink-0 text-green-600" aria-hidden="true" /> : <Circle className="size-5 shrink-0" aria-hidden="true" />}
                  <span>Progress appears on your dashboard</span>
                </div>
              </div>
              <p className="text-[13px] text-slate">You can keep going; this page checks for an answer every few seconds. Invites expire in 14 days, and you can resend from Settings.</p>
            </>
          )}
          {step === 4 && (
            <>
              <h1 className="text-[clamp(28px,4vw,38px)] font-extrabold tracking-[-0.02em]">How often do you want updates?</h1>
              <div className="flex flex-col gap-2.5" role="radiogroup" aria-label="Report emails">
                {FREQ.map((f) => (
                  <button key={f.k} type="button" role="radio" aria-checked={freq === f.k} onClick={() => setFreq(f.k)}
                    className={`flex cursor-pointer flex-col gap-1 rounded-[14px] border-2 p-[18px] text-left text-navy ${freq === f.k ? "border-blue-deep bg-[#f0f6ff]" : "border-line bg-white"}`}>
                    <span className="font-display text-lg font-bold">{f.t}</span><span className="text-sm text-slate">{f.d}</span>
                  </button>
                ))}
              </div>
              <p className="text-[13px] text-slate">Reports include only what {link?.name ?? first} chooses to share. You can change this any time in Settings.</p>
            </>
          )}

          <div className="flex items-center gap-3">
            {step > 1 && step !== 3 && <button type="button" onClick={() => setStep(step === 4 ? 3 : step - 1)} className="btn btn-secondary">Back</button>}
            {step === 2 && <Link to={paths.parentDashboard} className="text-sm font-semibold text-slate hover:text-navy">Skip for now</Link>}
            <span className="flex-1" />
            {step === 1 && <button type="button" onClick={() => setStep(2)} className="btn btn-primary px-[26px]">Continue</button>}
            {step === 2 && <button type="button" onClick={send} disabled={busy} aria-busy={busy} className="btn btn-primary px-[26px]">{busy ? "Sending…" : "Send invite"}</button>}
            {step === 3 && <button type="button" onClick={() => setStep(4)} className="btn btn-primary px-[26px]">Continue</button>}
            {step === 4 && <button type="button" onClick={finish} disabled={busy} aria-busy={busy} className="btn btn-primary px-[26px]">Go to dashboard</button>}
          </div>
        </div>
      </main>
    </div>
  );
}
