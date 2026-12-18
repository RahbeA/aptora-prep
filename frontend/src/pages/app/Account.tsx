import { CircleCheck, Download, Lock, LogOut } from "lucide-react";
import { useEffect, useMemo, useState, type ReactNode } from "react";
import { Link, useLocation, useNavigate } from "react-router";
import { AppShell } from "../../components/app/AppShell";
import { Switch } from "../../components/ds/controls";
import { CardSkeleton, Dialog, ErrorState, useToast } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { accountApi, initialsOf, savePrefs, usePrefs } from "../../lib/account";
import { ApiError } from "../../lib/api";
import { auth, loadSession, updateUser, useAuth, type Prefs } from "../../lib/auth";
import { GoogleCancelled, googleIdToken, useGoogleAvailable } from "../../lib/google";
import { useLoad } from "../../lib/courses";
import { DEFAULT_SHARE, familyApi, SHARE_LABELS, shortDate, takeInviteToken, type JoinPreview, type JoinWith, type MyParents, type Share, type ShareKey } from "../../lib/family";
import { fmtDate, learning, loadSummary, type ExamGoal } from "../../lib/learning";
import { paths } from "../../routes";

const DAYS = ["M", "T", "W", "T", "F", "S", "S"];
const DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
const GRADES = ["8th", "9th", "10th", "11th", "12th"];
const field = "flex flex-col gap-1.5 text-[13px] font-semibold";
const input = "input h-11 rounded-[10px] text-[15px]";

export function Card({ title, id, children, className = "" }: { title: ReactNode; id?: string; children: ReactNode; className?: string }) {
  return (
    <section id={id} className={`flex min-w-0 scroll-mt-24 flex-col gap-3.5 rounded-2xl border border-line bg-white p-5 ${className}`}>
      <h2 className="text-lg font-extrabold">{title}</h2>
      {children}
    </section>
  );
}

export function ToggleRow({ title, desc, checked, onChange }: { title: string; desc?: string; checked: boolean; onChange: (v: boolean) => void }) {
  return (
    <div className="flex items-center justify-between gap-3 border-b border-slate-100 py-2.5 last:border-0">
      <span className="flex flex-col">
        <span className="text-sm font-semibold">{title}</span>
        {desc && <span className="text-xs text-slate">{desc}</span>}
      </span>
      <Switch checked={checked} onChange={onChange} label={title} />
    </div>
  );
}

function Tabs() {
  const { pathname } = useLocation();
  return (
    <div role="tablist" className="flex gap-1 border-b border-line">
      {[[paths.profile, "Profile"], [paths.settings, "Settings"]].map(([to, l]) => {
        const on = pathname === to;
        return (
          <Link key={to} to={to} role="tab" aria-selected={on}
            className={`px-3.5 py-2.5 text-sm font-semibold ${on ? "text-navy shadow-[inset_0_-2px_0_#2563eb]" : "text-slate hover:text-navy"}`}>{l}</Link>
        );
      })}
    </div>
  );
}

function Frame({ title, children }: { title: string; children: ReactNode }) {
  useTitle(title);
  return (
    <AppShell role="student">
      <div className="flex flex-col gap-5">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <h1 className="text-[34px] font-extrabold tracking-[-0.025em]">{title}</h1>
          <Tabs />
        </div>
        {children}
      </div>
    </AppShell>
  );
}

// ---------- Profile ----------

export function ProfilePage() {
  return <Frame title="Profile"><ProfileBody /></Frame>;
}

type Form = {
  exam: ExamGoal; lead: "sat" | "act"; also: boolean; test_date: string; preset: string; target: string; days: string; minutes: number;
  study_time: NonNullable<Prefs["study_time"]>; hints: boolean; timer: boolean; explain: boolean; sound: boolean;
  name: string; email: string; password: string; grade: string;
};

function ProfileBody() {
  const { user } = useAuth();
  const prefs = usePrefs();
  const toast = useToast();
  const nav = useNavigate();
  const { data, error, reload } = useLoad("profile", learning.profile);
  const [form, setForm] = useState<Form | null>(null);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!data || !user || form) return;
    const p = data.profile;
    const lead = p.exam === "act" || (p.exam === "both" && p.lead_exam === "act") ? "act" : "sat";
    setForm({
      exam: p.exam === "both" ? lead : p.exam, lead, also: p.exam === "both",
      // A preset (such as the Kentucky state ACT) is kept as its key, so saving Settings never turns it into a plain date.
      preset: data.presets.some((x) => x.key === p.test_preset) ? p.test_preset : "", test_date: data.presets.some((x) => x.key === p.test_preset) ? "" : p.test_date ?? "", target: p.target_score ? String(p.target_score) : "",
      days: p.study_days, minutes: p.daily_minutes, study_time: prefs.study_time ?? "after_school",
      hints: prefs.hints ?? true, timer: prefs.timer ?? true, explain: prefs.explain ?? true, sound: prefs.sound ?? false,
      name: user.name || user.first_name, email: user.email, password: "", grade: user.grade || "11th",
    });
  }, [data, user, prefs, form]);

  if (error) return <ErrorState title="Couldn't load your profile" onRetry={reload} />;
  if (!data || !form || !user) return <CardSkeleton />;

  const set = (patch: Partial<Form>) => {
    setForm({ ...form, ...patch });
    setErrors({});
  };
  const examKey: "sat" | "act" = form.exam === "act" ? "act" : "sat";
  const other = examKey === "sat" ? "ACT" : "SAT";
  const dates = data.test_dates[examKey];
  const presets = data.presets.filter((x) => x.exam === examKey);
  const dateOptions = form.test_date && !dates.includes(form.test_date) ? [form.test_date, ...dates] : dates;
  const emailChanged = form.email.trim().toLowerCase() !== user.email.toLowerCase();
  const scale = examKey === "act" ? "1–36" : "400–1600";
  const joined = user.joined ? new Date(`${user.joined}T12:00:00`).toLocaleDateString("en-US", { month: "short", year: "numeric" }) : "";

  const save = async () => {
    setBusy(true);
    setErrors({});
    const exam: ExamGoal = form.exam === "unsure" ? "unsure" : form.also ? "both" : form.exam;
    try {
      await learning.saveProfile({
        exam, lead_exam: form.exam === "unsure" ? "" : (form.exam as "sat" | "act"), test_date: form.preset ? null : form.test_date || null,
        ...(form.preset ? { test_preset: form.preset } : form.test_date ? {} : { test_preset: "not_booked" }),
        target_score: form.target.trim() ? Number(form.target) : null, study_days: form.days, daily_minutes: form.minutes,
      });
      await savePrefs({ study_time: form.study_time, hints: form.hints, timer: form.timer, explain: form.explain, sound: form.sound });
      const r = await accountApi.save({ name: form.name, grade: form.grade, ...(emailChanged ? { email: form.email.trim(), password: form.password } : {}) });
      updateUser(r.user);
      void loadSummary(true);
      if (r.verify) {
        toast.show({ tone: "dark", text: `We sent a code to ${r.user.email}. Enter it to finish the change.` });
        nav(paths.verify);
        return;
      }
      setForm({ ...form, password: "" });
      toast.show({ tone: "dark", text: "Changes saved" });
    } catch (e) {
      if (e instanceof ApiError) {
        setErrors({ ...e.fields, ...(e.fields.target_score ? { target: e.fields.target_score } : {}) });
        toast.show({ tone: "dark", text: e.message || Object.values(e.fields)[0] || "Couldn't save. Check the highlighted fields." });
      } else toast.show({ tone: "dark", text: "Couldn't save. Try again." });
    } finally {
      setBusy(false);
    }
  };

  const err = (k: string) => errors[k] && <span role="alert" className="text-xs font-medium text-red-600">{errors[k]}</span>;

  return (
    <>
      <section className="flex flex-wrap items-center gap-5 rounded-[18px] border border-line bg-white p-[22px]">
        <span className="grid size-[72px] shrink-0 place-items-center rounded-full bg-[#dbe8fe] font-display text-[26px] font-extrabold text-blue-deep">{initialsOf(user.name || user.first_name, user.email)}</span>
        <div className="min-w-0 flex-[1_1_220px]">
          <p className="font-display text-2xl font-extrabold">{user.name || user.first_name}</p>
          <p className="mt-0.5 text-sm text-slate">{[user.grade && `Grade ${user.grade.replace(/\D/g, "")}`, joined && `member since ${joined}`].filter(Boolean).join(" · ")}</p>
        </div>
        <Link to={paths.aceCustomize} className="btn btn-secondary btn-sm">Customize Ace</Link>
      </section>

      <div className="grid gap-4 min-[860px]:grid-cols-2">
        <Card title="Exam goals">
          <label className={field}>Primary exam
            <select className={input} value={form.exam} onChange={(e) => {
              const exam = e.target.value as ExamGoal;
              set({ exam, test_date: "", preset: "", target: "", also: exam === "unsure" ? false : form.also });
            }}>
              <option value="sat">SAT</option><option value="act">ACT</option><option value="unsure">Not sure yet</option>
            </select>
          </label>
          {form.exam !== "unsure" && (
            <>
              <label className={field}>Target test date
                <select className={input} data-testid="settings-test-date" value={form.preset || form.test_date} onChange={(e) => {
                  const v = e.target.value;
                  set(presets.some((x) => x.key === v) ? { preset: v, test_date: "" } : { preset: "", test_date: v });
                }}>
                  <option value="">Not decided yet</option>
                  {presets.map((x) => <option key={x.key} value={x.key}>{x.label}</option>)}
                  {dateOptions.map((d) => <option key={d} value={d}>{fmtDate(d)}</option>)}
                </select>
                {err("test_date")}
              </label>
              <label className={field}>Target score
                <input className={input} inputMode="numeric" value={form.target} placeholder={scale} aria-invalid={!!errors.target}
                  onChange={(e) => set({ target: e.target.value.replace(/\D/g, "").slice(0, 4) })} />
                {err("target")}
              </label>
              <label className="flex items-center gap-2.5 text-sm">
                <input type="checkbox" checked={form.also} onChange={(e) => set({ also: e.target.checked })} className="size-[18px] accent-blue-deep" />
                Also preparing for the {other}
              </label>
            </>
          )}
        </Card>

        <Card title="Study schedule">
          <div className="grid grid-cols-7 gap-1.5" role="group" aria-label="Study days">
            {DAYS.map((d, i) => {
              const on = form.days[i] === "1";
              return (
                <button key={i} type="button" aria-pressed={on} aria-label={DAY_NAMES[i]}
                  onClick={() => {
                    const next = form.days.split("");
                    next[i] = on ? "0" : "1";
                    if (next.includes("1")) set({ days: next.join("") });
                  }}
                  className={`grid h-10 cursor-pointer place-items-center rounded-[10px] font-bold ${on ? "bg-blue-deep text-white" : "border-[1.5px] border-line text-slate"}`}>{d}</button>
              );
            })}
          </div>
          {err("study_days")}
          <label className={field}>Daily goal
            <select className={input} value={form.minutes} onChange={(e) => set({ minutes: Number(e.target.value) })}>
              {[15, 30, 45, 60].map((m) => <option key={m} value={m}>{m} minutes</option>)}
            </select>
          </label>
          <label className={field}>Preferred time
            <select className={input} value={form.study_time} onChange={(e) => set({ study_time: e.target.value as Form["study_time"] })}>
              <option value="after_school">After school (3–6 PM)</option><option value="evening">Evening (6–9 PM)</option><option value="morning">Morning</option>
            </select>
          </label>
        </Card>

        <Card title="Learning preferences">
          <div>
            <ToggleRow title="Hints before answers" desc="Ace offers a hint before showing the solution" checked={form.hints} onChange={(v) => set({ hints: v })} />
            <ToggleRow title="Show timer in practice" desc="Hide it to reduce pressure (timed sets always show it)" checked={form.timer} onChange={(v) => set({ timer: v })} />
            <ToggleRow title="Explain every answer" desc="Show explanations for correct answers too" checked={form.explain} onChange={(v) => set({ explain: v })} />
            <ToggleRow title="Sound effects" desc="In games and practice" checked={form.sound} onChange={(v) => set({ sound: v })} />
          </div>
        </Card>

        <Card title="Account details">
          <label className={field}>Name
            <input className={input} value={form.name} autoComplete="name" aria-invalid={!!errors.name} onChange={(e) => set({ name: e.target.value })} />
            {err("name")}
          </label>
          <label className={field}>Email
            <input className={input} type="email" value={form.email} autoComplete="email" aria-invalid={!!errors.email} onChange={(e) => set({ email: e.target.value })} />
            {err("email")}
            {!emailChanged && user.email_verified && <span className="flex items-center gap-1 text-xs font-semibold text-green-600"><CircleCheck className="size-[13px]" aria-hidden="true" />Verified</span>}
            {emailChanged && <span className="text-xs font-medium text-slate">You'll confirm the new address with a 6-digit code.</span>}
          </label>
          {emailChanged && (
            <label className={field}>Current password
              <input className={input} type="password" autoComplete="current-password" value={form.password} aria-invalid={!!errors.password} onChange={(e) => set({ password: e.target.value })} />
              {err("password")}
            </label>
          )}
          <label className={field}>Grade
            <select className={input} value={form.grade} onChange={(e) => set({ grade: e.target.value })}>
              {GRADES.map((g) => <option key={g} value={g}>{g}</option>)}
            </select>
          </label>
        </Card>
      </div>
      <div className="flex justify-end">
        <button type="button" onClick={save} disabled={busy} aria-busy={busy} className="btn btn-primary">{busy ? "Saving…" : "Save changes"}</button>
      </div>
    </>
  );
}

// ---------- Settings ----------

export function SettingsPage() {
  return <Frame title="Settings"><SettingsBody /></Frame>;
}

const SECTIONS: [string, string][] = [
  ["Account", paths.profile], ["Customize Ace", paths.aceCustomize], ["Sign-in", "#password"], ["Notifications", "#notifications"],
  ["Connected parent", "#parent"], ["Subscription", "#subscription"], ["Privacy", "#privacy"], ["Accessibility", "#accessibility"],
];

function SettingsBody() {
  const { user } = useAuth();
  const prefs = usePrefs();
  const toast = useToast();
  const nav = useNavigate();
  const [dialog, setDialog] = useState<null | "signout">(null);
  const { hash } = useLocation();
  useEffect(() => {
    if (!hash) return;
    const t = setTimeout(() => document.getElementById(hash.slice(1))?.scrollIntoView({ block: "start" }), 150);
    return () => clearTimeout(t);
  }, [hash]);
  const [busy, setBusy] = useState(false);

  const toggle = (key: keyof Prefs) => async (v: boolean) => {
    try {
      await savePrefs({ [key]: v });
    } catch {
      toast.show({ tone: "dark", text: "Couldn't save that setting. Try again." });
    }
  };
  const on = (key: keyof Prefs, dflt = false) => (prefs[key] as boolean | undefined) ?? dflt;

  const signOut = async () => {
    setBusy(true);
    await auth.logout().catch(() => {});
    nav(paths.login);
  };
  return (
    <div className="flex flex-wrap items-start gap-4">
      <nav aria-label="Settings sections" className="flex w-full gap-1 overflow-x-auto pb-1 min-[900px]:sticky min-[900px]:top-5 min-[900px]:w-[200px] min-[900px]:flex-col min-[900px]:overflow-visible">
        {SECTIONS.map(([l, to]) => to.startsWith("#")
          ? <a key={l} href={to} className="shrink-0 rounded-[9px] px-3 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100 hover:text-navy">{l}</a>
          : <Link key={l} to={to} className="shrink-0 rounded-[9px] px-3 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100 hover:text-navy">{l}</Link>)}
      </nav>
      <div className="flex min-w-0 flex-[1_1_480px] flex-col gap-4">
        <SignInCard />

        <Card title="Notifications" id="notifications">
          <div>
            <ToggleRow title="Daily study reminder" desc="In your notifications on study days until you reach your goal" checked={on("n_reminder", true)} onChange={toggle("n_reminder")} />
            <ToggleRow title="Streak at risk" desc="In your notifications when today's goal is all that's left to keep your streak" checked={on("n_streak", true)} onChange={toggle("n_streak")} />
            <ToggleRow title="Weekly progress email" desc={`Sundays, to ${user?.email}`} checked={on("n_weekly")} onChange={toggle("n_weekly")} />
            <ToggleRow title="New challenges" desc="Today's daily game in your notifications" checked={on("n_challenges", true)} onChange={toggle("n_challenges")} />
          </div>
        </Card>

        <ParentCard />

        <Card title="Subscription" id="subscription">
          <div className="flex flex-wrap items-center justify-between gap-3">
            {user?.founding_100 ? (
              <p className="text-sm text-slate-600"><strong className="text-navy">Pro, free for good.</strong> You were one of the first 100 people on the waitlist.</p>
            ) : (
              <>
                <p className="text-sm text-slate-600"><strong className="text-navy">Free plan.</strong> Paid plans aren't available yet.</p>
                <Link to={paths.pricing} className="btn btn-secondary btn-sm">See plans</Link>
              </>
            )}
          </div>
        </Card>

        <PrivacyCard deletes="your progress, notes and parent connections" />

        <Card title="Accessibility" id="accessibility">
          <div>
            <ToggleRow title="Larger text" desc="Makes text and controls about 12% larger" checked={on("large_text")} onChange={toggle("large_text")} />
            <ToggleRow title="Reduce motion" desc="Turns off animations, including Ace's" checked={on("reduce_motion")} onChange={toggle("reduce_motion")} />
            <ToggleRow title="Dyslexia-friendly passages" desc="Plainer font and wider spacing in reading passages" checked={on("dyslexia")} onChange={toggle("dyslexia")} />
            <ToggleRow title="Extended time" desc="Adds 50% time to timed practice sets (not official accommodations)" checked={on("extended_time")} onChange={toggle("extended_time")} />
          </div>
        </Card>

        <button type="button" onClick={() => setDialog("signout")} className="btn btn-secondary self-start"><LogOut className="size-4" aria-hidden="true" />Sign out</button>
      </div>

      <Dialog open={dialog === "signout"} title="Sign out?" onClose={() => setDialog(null)}
        actions={<>
          <button type="button" onClick={() => setDialog(null)} className="btn btn-secondary btn-sm">Stay</button>
          <button type="button" onClick={signOut} disabled={busy} aria-busy={busy} className="btn btn-danger btn-sm">Sign out</button>
        </>}>
        Your progress is saved. {user?.has_password === false ? "Use Continue with Google to log back in." : "You'll need your password to log back in."}
      </Dialog>
    </div>
  );
}

/** Download my data and delete account. Shared by the student and parent settings pages. */
export function PrivacyCard({ deletes, note }: { deletes: string; note?: ReactNode }) {
  const { user } = useAuth();
  const nav = useNavigate();
  const [open, setOpen] = useState(false);
  const [pw, setPw] = useState("");
  const [pwErr, setPwErr] = useState("");
  const [busy, setBusy] = useState(false);
  const google = user?.has_password === false;
  const remove = async () => {
    setBusy(true);
    setPwErr("");
    try {
      await accountApi.remove(google ? { confirm: pw } : { password: pw });
      await auth.logout().catch(() => {});
      nav(paths.home);
    } catch (e) {
      setPwErr(e instanceof ApiError ? e.fields.password || e.fields.confirm || e.message : "Couldn't delete the account. Try again.");
      setBusy(false);
    }
  };
  return (
    <Card title="Privacy" id="privacy">
      <p className="text-sm text-slate-600">Download a copy of everything Aptora stores about you, or delete your account and all of its data.</p>
      <div className="flex flex-wrap gap-2">
        <a href={accountApi.exportUrl} download className="btn btn-secondary btn-sm"><Download className="size-4" aria-hidden="true" />Download my data</a>
        <button type="button" onClick={() => { setPw(""); setPwErr(""); setOpen(true); }} className="btn btn-sm border border-red-200 bg-white text-red-700 hover:bg-red-50">Delete account</button>
      </div>
      <Dialog open={open} title="Delete your account?" onClose={() => setOpen(false)}
        actions={<>
          <button type="button" onClick={() => setOpen(false)} className="btn btn-secondary btn-sm">Keep it</button>
          <button type="button" onClick={remove} disabled={busy} aria-busy={busy} className="btn btn-danger btn-sm">Delete account</button>
        </>}>
        <p>This permanently deletes {deletes}. It can't be undone. Download your data first if you want a copy.</p>
        {note && <p className="mt-2">{note}</p>}
        <label className="mt-3 flex flex-col gap-1.5 text-[13px] font-semibold text-navy">
          {google ? `Type your email (${user?.email}) to confirm` : "Enter your password to confirm"}
          <input type={google ? "email" : "password"} autoComplete={google ? "off" : "current-password"} value={pw} onChange={(e) => setPw(e.target.value)} aria-invalid={!!pwErr} className="input h-11" />
          {pwErr && <span role="alert" className="text-xs font-medium text-red-600">{pwErr}</span>}
        </label>
      </Dialog>
    </Card>
  );
}

/** Password plus Google sign-in. Shared by the student and parent settings pages. */
export function SignInCard() {
  const { user } = useAuth();
  const toast = useToast();
  const googleOn = useGoogleAvailable();
  const hasPw = user?.has_password !== false;
  const [cur, setCur] = useState("");
  const [next, setNext] = useState("");
  const [errs, setErrs] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState<"" | "pw" | "google">("");

  const go = async () => {
    setBusy("pw");
    setErrs({});
    try {
      await accountApi.password(hasPw ? cur : "", next);
      setCur("");
      setNext("");
      if (!hasPw) await loadSession(true);
      toast.show({ tone: "dark", text: hasPw ? "Password updated. Other devices are signed out." : "Password set. You can now log in with your email too." });
    } catch (e) {
      setErrs(e instanceof ApiError ? e.fields : {});
      if (!(e instanceof ApiError) || !Object.keys(e.fields).length) toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't update the password." });
    } finally {
      setBusy("");
    }
  };

  const google = async () => {
    setBusy("google");
    try {
      if (user?.google) {
        await auth.unlinkGoogle();
        toast.show({ tone: "dark", text: "Google disconnected. Log in with your email and password." });
      } else {
        const r = await accountApi.linkGoogle(await googleIdToken());
        updateUser(r.user);
        toast.show({ tone: "dark", text: "Google connected. You can use it to log in." });
      }
    } catch (e) {
      if (!(e instanceof GoogleCancelled)) toast.show({ tone: "dark", text: e instanceof Error ? e.message : "That didn't work. Try again." });
    } finally {
      setBusy("");
    }
  };

  return (
    <Card title="Sign-in" id="password">
      <div className="flex flex-col gap-1">
        <p className="text-sm font-semibold text-navy">{hasPw ? "Password" : "Add a password"}</p>
        {!hasPw && <p className="text-[13px] text-slate-600">You sign in with Google. A password lets you also log in with {user?.email}.</p>}
      </div>
      <div className="flex flex-wrap gap-3">
        {hasPw && (
          <label className={`${field} flex-[1_1_200px]`}>Current password
            <input type="password" autoComplete="current-password" className={input} value={cur} aria-invalid={!!errs.current} onChange={(e) => setCur(e.target.value)} />
            {errs.current && <span role="alert" className="text-xs font-medium text-red-600">{errs.current}</span>}
          </label>
        )}
        <label className={`${field} flex-[1_1_200px]`}>New password
          <input type="password" autoComplete="new-password" className={input} value={next} aria-invalid={!!errs.new} onChange={(e) => setNext(e.target.value)} />
          {errs.new && <span role="alert" className="text-xs font-medium text-red-600">{errs.new}</span>}
        </label>
      </div>
      <button type="button" onClick={go} disabled={!!busy} aria-busy={busy === "pw"} className="btn btn-secondary btn-sm self-start">{hasPw ? "Update password" : "Set password"}</button>
      {(googleOn || user?.google) && (
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-line pt-4">
          <div className="min-w-0">
            <p className="text-sm font-semibold text-navy">Google</p>
            <p className="text-[13px] text-slate-600">
              {user?.google ? (hasPw ? "Connected. You can log in with Google or your password." : "Connected. Set a password above before you can disconnect it.")
                : "Log in with one click using your Google account."}
            </p>
          </div>
          <button type="button" onClick={google} disabled={!!busy || (user?.google && !hasPw)} aria-busy={busy === "google"} className="btn btn-secondary btn-sm">
            {user?.google ? "Disconnect" : "Connect Google"}
          </button>
        </div>
      )}
    </Card>
  );
}

function ShareToggles({ share, onChange, disabled }: { share: Share; onChange: (s: Share) => void; disabled?: boolean }) {
  return (
    <div>
      {(Object.keys(SHARE_LABELS) as ShareKey[]).map((k) => (
        <div key={k} className="flex items-center justify-between gap-3 py-1.5 text-sm">
          <span>{SHARE_LABELS[k]}</span>
          <Switch checked={share[k]} label={SHARE_LABELS[k]} onChange={(v) => !disabled && onChange({ ...share, [k]: v })} />
        </div>
      ))}
    </div>
  );
}

function ParentCard() {
  const toast = useToast();
  const { data, error, reload } = useLoad("my-parents", familyApi.mine);
  const [state, setState] = useState<MyParents | null>(null);
  const [draft, setDraft] = useState<Record<number, Share>>({});
  const [confirm, setConfirm] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  const d = state ?? data;
  const shareFor = useMemo(() => (id: number) => draft[id] ?? DEFAULT_SHARE, [draft]);

  const act = async (id: number, action: "accept" | "decline" | "share" | "disconnect", share?: Share, msg?: string) => {
    setBusy(true);
    try {
      setState(await familyApi.act(id, action, share));
      if (msg) toast.show({ tone: "dark", text: msg });
    } catch (e) {
      toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't save. Try again." });
      reload();
      setState(null);
    } finally {
      setBusy(false);
    }
  };

  // Parent code or invite link (#parent=<token>): show whose it is, then connect once the student accepts.
  const [joining, setJoining] = useState<(JoinPreview & { with: JoinWith; share: Share }) | null>(null);
  const [code, setCode] = useState("");
  const [codeErr, setCodeErr] = useState("");
  const look = async (w: JoinWith) => {
    setBusy(true);
    setCodeErr("");
    try {
      setJoining({ ...(await familyApi.preview(w)), with: w, share: DEFAULT_SHARE });
    } catch (e) {
      setCodeErr(e instanceof ApiError ? e.message : "Couldn't check that code. Try again.");
    } finally {
      setBusy(false);
    }
  };
  useEffect(() => {
    const token = takeInviteToken();
    if (token) void look({ token });
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const join = async () => {
    if (!joining) return;
    setBusy(true);
    try {
      setState(await familyApi.join(joining.with, joining.share));
      toast.show({ tone: "dark", text: `Connected to ${joining.parent.name}` });
      setJoining(null);
      setCode("");
    } catch (e) {
      setCodeErr(e instanceof ApiError ? e.message : "Couldn't connect. Try again.");
      setJoining(null);
    } finally {
      setBusy(false);
    }
  };

  const leaving = d?.links.find((l) => l.id === confirm);
  return (
    <Card title="Connected parent" id="parent">
      {joining && (
        <div className="flex flex-col gap-3 rounded-xl border-[1.5px] border-dashed border-blue/50 bg-sky/50 p-3.5" data-testid="join-preview">
          <div className="flex items-center gap-3">
            <span className="grid size-10 shrink-0 place-items-center rounded-full bg-navy text-sm font-bold text-white">{joining.parent.initials}</span>
            <span className="min-w-0 flex-1">
              <span className="block font-semibold">Connect with {joining.parent.name}?</span>
              <span className="text-xs text-slate">They'll see only what you choose. You can change it or disconnect any time.</span>
            </span>
          </div>
          <p className="text-[13px] font-bold">Choose what {joining.parent.name.split(" ")[0]} can see</p>
          <ShareToggles share={joining.share} onChange={(s) => setJoining({ ...joining, share: s })} />
          <div className="flex flex-wrap gap-2">
            <button type="button" disabled={busy} onClick={join} className="btn btn-primary btn-sm">Accept</button>
            <button type="button" disabled={busy} onClick={() => setJoining(null)} className="btn btn-secondary btn-sm">Not now</button>
          </div>
        </div>
      )}
      {error && <p className="text-sm text-slate">Couldn't load parent connections. <button type="button" onClick={reload} className="cursor-pointer font-semibold text-blue-deep">Try again</button></p>}
      {!d && !error && <div className="h-16 animate-pulse rounded-xl bg-slate-100" />}
      {d && d.invites.map((inv) => (
        <div key={inv.id} className="flex flex-col gap-3 rounded-xl border-[1.5px] border-dashed border-blue/50 bg-sky/50 p-3.5">
          <div className="flex items-center gap-3">
            <span className="grid size-10 shrink-0 place-items-center rounded-full bg-navy text-sm font-bold text-white">{inv.initials}</span>
            <span className="min-w-0 flex-1">
              <span className="block font-semibold">{inv.parent} wants to see your progress</span>
              <span className="text-xs text-slate">{inv.parent_email} · invite expires {shortDate(inv.expires)}</span>
            </span>
          </div>
          <p className="text-[13px] font-bold">Choose what {inv.parent.split(" ")[0]} can see</p>
          <ShareToggles share={shareFor(inv.id)} onChange={(s) => setDraft({ ...draft, [inv.id]: s })} />
          <div className="flex flex-wrap gap-2">
            <button type="button" disabled={busy} onClick={() => act(inv.id, "accept", shareFor(inv.id), `Connected to ${inv.parent}`)} className="btn btn-primary btn-sm">Accept</button>
            <button type="button" disabled={busy} onClick={() => act(inv.id, "decline", undefined, "Invite declined")} className="btn btn-secondary btn-sm">Decline</button>
          </div>
        </div>
      ))}
      {d && d.links.map((l) => (
        <div key={l.id} className="flex flex-col gap-2">
          <div className="flex items-center gap-3 rounded-xl bg-slate-50 p-3">
            <span className="grid size-10 shrink-0 place-items-center rounded-full bg-navy text-sm font-bold text-white">{l.initials}</span>
            <span className="min-w-0 flex-1">
              <span className="block font-semibold">{l.parent}</span>
              <span className="text-xs text-slate">{l.since ? `Connected ${shortDate(l.since)}` : "Connected"}</span>
            </span>
            <button type="button" onClick={() => setConfirm(l.id)} className="cursor-pointer rounded-[9px] border border-red-200 bg-white px-[11px] py-[7px] text-[13px] font-semibold text-red-700">Disconnect</button>
          </div>
          <p className="mt-1 text-[13px] font-bold">What {l.parent.split(" ")[0]} can see</p>
          <ShareToggles share={l.share} disabled={busy} onChange={(s) => act(l.id, "share", s, "Sharing updated")} />
        </div>
      ))}
      {d && !d.links.length && !d.invites.length && (
        <p className="text-sm leading-relaxed text-slate-600">No parent is connected. A parent or guardian can create a free parent account, then give you their <strong className="text-navy">parent code</strong> or invite link, or invite <strong className="text-navy">your account email</strong>. You choose what to share.</p>
      )}
      {!joining && (
        <form className="flex flex-wrap items-end gap-2" onSubmit={(e) => { e.preventDefault(); if (code.trim()) void look({ code }); }}>
          <label className="flex flex-[0_1_220px] flex-col gap-1.5 text-[13px] font-semibold">Parent code
            <input className="input h-11 font-mono uppercase tracking-[0.12em]" value={code} maxLength={9} autoComplete="off" autoCapitalize="characters" spellCheck={false}
              placeholder="ABC-123" aria-invalid={!!codeErr} aria-describedby={codeErr ? "parent-code-err" : undefined} onChange={(e) => { setCode(e.target.value); setCodeErr(""); }} />
          </label>
          <button type="submit" disabled={busy || !code.trim()} className="btn btn-secondary btn-sm h-11">Connect</button>
        </form>
      )}
      {codeErr && <p id="parent-code-err" role="alert" className="text-xs font-medium text-red-600">{codeErr}</p>}
      <p className="flex items-center gap-1.5 text-xs text-slate"><Lock className="size-[13px] shrink-0" aria-hidden="true" />Notes and individual answers are never shared.</p>
      <Dialog open={!!leaving} title={`Disconnect ${leaving?.parent ?? ""}?`} onClose={() => setConfirm(null)}
        actions={<>
          <button type="button" onClick={() => setConfirm(null)} className="btn btn-secondary btn-sm">Keep it</button>
          <button type="button" disabled={busy} onClick={async () => { if (leaving) await act(leaving.id, "disconnect", undefined, "Parent disconnected"); setConfirm(null); }} className="btn btn-danger btn-sm">Disconnect</button>
        </>}>
        {leaving?.parent.split(" ")[0]} will stop seeing your progress and reports. You can reconnect later by accepting a new invite.
      </Dialog>
    </Card>
  );
}
