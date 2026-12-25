import { ArrowLeft, CircleAlert, CircleCheck, GraduationCap, MailCheck, Users } from "lucide-react";
import { useEffect, useId, useRef, useState, type FormEvent, type InputHTMLAttributes, type ReactNode } from "react";
import { Link, Navigate, useNavigate, useSearchParams } from "react-router";
import { Ace, AceEngine, type AceMood } from "../components/Ace";
import { LogoMark } from "../components/Logo";
import { ApiError, type FieldErrors } from "../lib/api";
import { auth, setDetailsLater, updateUser, useAuth, type Birth, type Grade, type Role, type User } from "../lib/auth";
import { GoogleCancelled, googleIdToken, useGoogleAvailable } from "../lib/google";
import { payLink } from "../lib/billing";
import { homeFor, onboardingFor, paths, safeNext } from "../routes";

/** New accounts go to onboarding, except a parent who came from a student's pay link (B2). */
const afterSignup = (role: string | null | undefined) => (role === "parent" && payLink()) || onboardingFor(role);

export type AuthView = "login" | "signup" | "forgot" | "reset" | "verify";

const emailOk = (e: string) => /.+@.+\..+/.test(e.trim());

// ---------- Layout ----------

const ASIDES: Record<string, [string, string]> = {
  login: ["Welcome back.", "Pick up your lessons and practice where you left off."],
  "signup-student": ["Find out where you stand.", "Start with a free diagnostic, then work through lessons and practice at your own pace."],
  "signup-parent": ["Support without hovering.", "See the study time, progress and goals your student chooses to share."],
  forgot: ["It happens.", "Reset links expire after 30 minutes for your security."],
  reset: ["Almost there.", "Use at least 8 characters. Longer is stronger."],
  verify: ["One last step.", "Verifying your email helps keep your account secure."],
};

function AuthLayout({ aside, mood, children }: { aside: string; mood: AceMood; children: ReactNode }) {
  const [head, body] = ASIDES[aside] ?? ASIDES.login;
  return (
    <div className="flex min-h-svh flex-wrap">
      <div className="flex min-w-0 flex-[1_1_520px] flex-col px-[clamp(20px,5vw,64px)] py-6">
        <Link to={paths.home} className="inline-flex items-center gap-2 self-start" aria-label="Aptora home">
          <LogoMark className="h-7 w-auto text-blue" />
          <span className="font-display text-2xl font-bold tracking-[-0.02em] text-navy">Aptora</span>
        </Link>
        <main id="main" className="flex flex-1 items-center justify-center py-10">
          <div className="flex w-full max-w-[420px] flex-col gap-[22px]">{children}</div>
        </main>
        <p className="text-xs text-slate">
          © 2026 Aptora · <a href={paths.privacy} className="hover:text-navy">Privacy</a> · <a href={paths.terms} className="hover:text-navy">Terms</a>
        </p>
      </div>
      <aside className="sheet-dark hidden flex-[0_0_44%] flex-col items-center justify-center gap-7 bg-navy p-12 text-white min-[960px]:flex">
        <Ace mood={mood} name="auth" intro="wave" className="size-40 shrink-0" />
        <div className="flex max-w-[380px] flex-col gap-3 text-center">
          <p className="font-display text-[30px] font-bold leading-tight">{head}</p>
          <p className="leading-relaxed text-slate-300">{body}</p>
        </div>
      </aside>
    </div>
  );
}

// ---------- Pieces ----------

function Heading({ title, sub, eyebrow }: { title: string; sub?: ReactNode; eyebrow?: ReactNode }) {
  return (
    <div className="flex flex-col gap-2">
      {eyebrow}
      <h1 className="text-[34px] font-extrabold tracking-[-0.02em]">{title}</h1>
      {sub && <p className="leading-relaxed text-slate">{sub}</p>}
    </div>
  );
}

function Field({ label, error, extra, hint, ...input }: { label: ReactNode; error?: string; extra?: ReactNode; hint?: ReactNode } & InputHTMLAttributes<HTMLInputElement>) {
  const id = useId();
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="flex justify-between text-sm font-semibold">
        {label}
        {extra}
      </label>
      <input id={id} className="input" aria-invalid={!!error} aria-describedby={error ? `${id}-err` : undefined} {...input} />
      {hint}
      {error && <span id={`${id}-err`} className="text-[13px] font-medium text-red-600">{error}</span>}
    </div>
  );
}

function Submit({ busy, children, busyLabel }: { busy?: boolean; children: ReactNode; busyLabel?: string }) {
  return (
    <button type="submit" disabled={busy} aria-busy={busy} className="btn btn-primary min-h-[50px] w-full text-base">
      {busy ? busyLabel ?? "Working…" : children}
    </button>
  );
}

function Alert({ children }: { children: ReactNode }) {
  return (
    <div role="alert" className="pop flex items-start gap-2.5 rounded-xl border border-red-200 bg-red-50 px-3.5 py-3 text-sm text-red-700">
      <CircleAlert className="mt-px size-[18px] shrink-0" aria-hidden="true" />
      <span>{children}</span>
    </div>
  );
}

function strength(pw: string) {
  return [pw.length >= 8, /[A-Z]/.test(pw) && /[a-z]/.test(pw), /\d/.test(pw), /[^A-Za-z0-9]/.test(pw)].filter(Boolean).length;
}

function PasswordHint({ pw, tried, meter = false }: { pw: string; tried: boolean; meter?: boolean }) {
  const sc = strength(pw);
  const color = sc >= 3 ? "#16a34a" : sc === 2 ? "#f59e0b" : "#ef4444";
  const text = pw
    ? sc >= 3 ? "Strong password" : sc === 2 ? "Okay. Add a number or symbol to make it stronger." : "Too weak. Use at least 8 characters."
    : "At least 8 characters";
  return (
    <>
      {meter && (
        <span className="mt-0.5 grid grid-cols-4 gap-1" aria-hidden="true">
          {[1, 2, 3, 4].map((i) => (
            <span key={i} className="h-1 rounded" style={{ background: sc >= i ? color : "#e2e8f0" }} />
          ))}
        </span>
      )}
      <span className="text-xs font-medium" style={{ color: pw ? color : tried && pw.length < 8 ? "#dc2626" : "#64748b" }} aria-live="polite">
        {text}
      </span>
    </>
  );
}

function errorOf(e: unknown): { message: string; fields: FieldErrors } {
  return e instanceof ApiError ? { message: e.message, fields: e.fields } : { message: "Something went wrong. Please try again.", fields: {} };
}

// ---------- Age gate ----------

const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const THIS_YEAR = new Date().getFullYear();
const YEARS = Array.from({ length: 100 }, (_, i) => THIS_YEAR - i);
const NO_BIRTH: Birth = { birth_month: null, birth_year: null };
const AGE_BLOCK = "aptora_age_block";
const isUnder13 = (e: unknown) => e instanceof ApiError && e.fields.code === "under_13";

/** Once turned away, this tab keeps showing the message instead of letting the form be retried. Nothing is sent anywhere. */
function ageBlocked() {
  try {
    return sessionStorage.getItem(AGE_BLOCK) === "1";
  } catch {
    return false;
  }
}
function rememberAgeBlock() {
  try {
    sessionStorage.setItem(AGE_BLOCK, "1");
  } catch {
    /* storage blocked: the server still refuses */
  }
}

/** Birth month and year, with no hint of the age limit (a neutral age screen). */
function BirthPicker({ birth, setBirth, error }: { birth: Birth; setBirth: (b: Birth) => void; error?: string }) {
  const id = useId();
  return (
    <fieldset className="flex flex-col gap-1.5" aria-describedby={error ? `${id}-err` : `${id}-hint`}>
      <legend className="mb-1.5 text-sm font-semibold">Date of birth</legend>
      <span className="grid grid-cols-[3fr_2fr] gap-2">
        <label className="sr-only" htmlFor={`${id}-m`}>Birth month</label>
        <select id={`${id}-m`} className="input" aria-invalid={!!error} value={birth.birth_month ?? ""}
          onChange={(e) => setBirth({ ...birth, birth_month: e.target.value ? Number(e.target.value) : null })}>
          <option value="">Month</option>
          {MONTHS.map((m, i) => <option key={m} value={i + 1}>{m}</option>)}
        </select>
        <label className="sr-only" htmlFor={`${id}-y`}>Birth year</label>
        <select id={`${id}-y`} className="input" aria-invalid={!!error} value={birth.birth_year ?? ""}
          onChange={(e) => setBirth({ ...birth, birth_year: e.target.value ? Number(e.target.value) : null })}>
          <option value="">Year</option>
          {YEARS.map((y) => <option key={y} value={y}>{y}</option>)}
        </select>
      </span>
      {error ? (
        <span id={`${id}-err`} className="text-[13px] font-medium text-red-600">{error}</span>
      ) : (
        <span id={`${id}-hint`} className="text-xs text-slate">We only ask for the month and year.</span>
      )}
    </fieldset>
  );
}

const birthError = (birth: Birth, server: FieldErrors, tried: boolean) =>
  server.birth_month || server.birth_year || (tried && (!birth.birth_month || !birth.birth_year) ? "Choose your birth month and year" : undefined);

function AgeBlocked() {
  return (
    <AuthLayout aside="signup-student" mood="sad">
      <Heading
        title="Sorry, we can't create your account"
        sub="Aptora is only for people 13 and older. We haven't saved anything you entered."
      />
      <Link to={paths.home} className="btn btn-secondary min-h-[50px] w-full text-base">Back to the home page</Link>
    </AuthLayout>
  );
}

/** Accounts with no birth details or an older terms acceptance: asked after login. "Not now" always works,
 * so nobody is locked out. An under-13 answer closes the account (the server signs it out). */
function DetailsPrompt({ user, onDone }: { user: User | null; onDone: () => void }) {
  const askBirth = user?.needs_birth !== false;
  const [birth, setBirth] = useState<Birth>(NO_BIRTH);
  const [agree, setAgree] = useState(false);
  const [tried, setTried] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [closed, setClosed] = useState("");
  const [server, setServer] = useState<FieldErrors>({});

  async function submit(e: FormEvent) {
    e.preventDefault();
    setTried(true);
    if ((askBirth && (!birth.birth_month || !birth.birth_year)) || !agree) return;
    setBusy(true);
    setError("");
    setServer({});
    try {
      await auth.details(askBirth ? { ...birth, agree } : { agree });
      return onDone();
    } catch (err) {
      if (err instanceof ApiError && err.fields.code === "under_13_closed") {
        updateUser(null);
        return setClosed(err.message);
      }
      const { message, fields } = errorOf(err);
      setServer(fields);
      if (!Object.keys(fields).length) setError(message);
    }
    setBusy(false);
  }

  if (closed) {
    return (
      <AuthLayout aside="signup-student" mood="sad">
        <Heading title="This account is closed" sub={closed} />
        <Link to={paths.home} className="btn btn-secondary min-h-[50px] w-full text-base">Back to the home page</Link>
      </AuthLayout>
    );
  }
  return (
    <AuthLayout aside="login" mood="idle">
      <Heading title="One quick thing" sub={askBirth
        ? "We now ask everyone for their birth month and year, and to accept our Terms and Privacy Policy."
        : "Our Terms and Privacy Policy have changed. Please review and accept them."} />
      {error && <Alert>{error}</Alert>}
      <form onSubmit={submit} noValidate className="flex flex-col gap-4">
        {askBirth && <BirthPicker birth={birth} setBirth={(b) => { setBirth(b); setServer({}); }} error={birthError(birth, server, tried)} />}
        <AgreeBox agree={agree} setAgree={setAgree} error={server.agree || (tried && !agree ? "Please accept the terms to continue" : "")} />
        <Submit busy={busy} busyLabel="Saving…">Save and continue</Submit>
      </form>
      <button type="button" onClick={() => { setDetailsLater(); onDone(); }} className="cursor-pointer text-center text-sm font-semibold text-slate hover:text-navy">
        Not now
      </button>
    </AuthLayout>
  );
}

// ---------- Views ----------

function Login() {
  const nav = useNavigate();
  const [params] = useSearchParams();
  const [email, setEmail] = useState("");
  const [pw, setPw] = useState("");
  const [remember, setRemember] = useState(true);
  const [tried, setTried] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [prompt, setPrompt] = useState<User | null>(null);
  const g = useGoogleSignIn();
  const go = (user: User) => nav(user.email_verified ? safeNext(params.get("next")) ?? homeFor(user.role) : paths.verify);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setTried(true);
    if (!emailOk(email) || !pw) return;
    setBusy(true);
    setError("");
    try {
      const user = await auth.login({ email, password: pw, remember });
      if (user.needs_details) return setPrompt(user);
      go(user);
    } catch (err) {
      setError(errorOf(err).message);
      AceEngine.emit("incorrect", { target: "auth" });
      setBusy(false);
    }
  }

  if (prompt) return <DetailsPrompt user={prompt} onDone={() => go(prompt)} />;
  if (g.prompt) return <DetailsPrompt user={g.prompt} onDone={g.proceed} />;
  if (g.pending) return <GoogleFinish pending={g.pending} onBack={() => g.setPending(null)} onDone={g.finish} />;

  return (
    <AuthLayout aside="login" mood={error || g.error ? "sad" : "idle"}>
      <Heading title="Welcome back" sub="Log in to pick up where you left off." />
      {error && <Alert>{error}</Alert>}
      {g.error && <Alert>{g.error}</Alert>}
      <form onSubmit={submit} noValidate className="flex flex-col gap-4">
        <Field label="Email" type="email" autoComplete="email" placeholder="you@example.com" value={email}
          onChange={(e) => { setEmail(e.target.value); setError(""); }}
          error={tried && !emailOk(email) ? "Enter a valid email address" : undefined} />
        <Field label="Password" type="password" autoComplete="current-password" value={pw}
          onChange={(e) => { setPw(e.target.value); setError(""); }}
          error={tried && !pw ? "Enter your password" : undefined}
          extra={<Link to={paths.forgot} className="text-[13px] font-medium text-blue-deep hover:text-[#1d54d0]">Forgot password?</Link>} />
        <label className="flex items-center gap-2 text-sm text-slate-600">
          <input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} className="size-4 accent-blue-deep" />
          Keep me logged in
        </label>
        <Submit busy={busy} busyLabel="Logging in…">Log in</Submit>
      </form>
      {g.available && (
        <>
          <OrDivider />
          <GoogleButton busy={g.busy} onClick={() => void g.start()} />
        </>
      )}
      <p className="text-center text-sm text-slate">
        New to Aptora? <Link to={paths.signup} className="font-semibold text-blue-deep">Create an account</Link>
      </p>
    </AuthLayout>
  );
}

const GRADES: Grade[] = ["8th", "9th", "10th", "11th", "12th"];

function Signup() {
  const nav = useNavigate();
  const [params] = useSearchParams();
  const [step, setStep] = useState<"role" | "details">("role");
  const [role, setRole] = useState<Role>(params.get("role") === "parent" ? "parent" : "student");
  const [first, setFirst] = useState("");
  const [email, setEmail] = useState(params.get("email") ?? "");
  const [pw, setPw] = useState("");
  const [grade, setGrade] = useState<Grade>("11th");
  const [birth, setBirth] = useState<Birth>(NO_BIRTH);
  const [agree, setAgree] = useState(false);
  const [tried, setTried] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [server, setServer] = useState<FieldErrors>({});
  const [blocked, setBlocked] = useState(ageBlocked);
  const g = useGoogleSignIn();

  const pick = (r: Role) => {
    setRole(r);
    AceEngine.emit(r === "student" ? "perk" : "nod", { target: "auth" });
  };

  async function submit(e: FormEvent) {
    e.preventDefault();
    setTried(true);
    if (!first.trim() || !emailOk(email) || pw.length < 8 || !birth.birth_month || !birth.birth_year || !agree) return;
    setBusy(true);
    setError("");
    setServer({});
    try {
      await auth.signup({ role, first_name: first.trim(), email: email.trim(), password: pw, grade: role === "student" ? grade : "", agree, ...birth });
      nav(paths.verify);
    } catch (err) {
      if (isUnder13(err)) {
        rememberAgeBlock();
        return setBlocked(true);
      }
      const { message, fields } = errorOf(err);
      setServer(fields);
      if (!Object.keys(fields).length) setError(message);
      setBusy(false);
    }
  }

  const roleCard = (r: Role, Icon: typeof Users, iconBg: string, title: string, body: string) => (
    <RoleCard r={r} selected={role === r} onPick={pick} Icon={Icon} iconBg={iconBg} title={title} body={body} />
  );

  if (blocked) return <AgeBlocked />;
  if (g.prompt) return <DetailsPrompt user={g.prompt} onDone={g.proceed} />;
  if (g.pending) return <GoogleFinish pending={g.pending} role={role} onBack={() => g.setPending(null)} onDone={g.finish} />;

  if (step === "role") {
    return (
      <AuthLayout aside={`signup-${role}`} mood="idle">
        <Heading
          eyebrow={<p className="text-[13px] font-semibold text-blue-deep">Step 1 of 2</p>}
          title="Who's signing up?"
          sub="Students and parents get different accounts. You can connect them later."
        />
        <div className="flex flex-col gap-3">
          {roleCard("student", GraduationCap, "bg-blue-deep", "I'm a student", "Take the diagnostic and get a study plan")}
          {roleCard("parent", Users, "bg-navy", "I'm a parent or guardian", "Support your student and see their progress")}
        </div>
        <button type="button" onClick={() => { setStep("details"); setTried(false); }} className="btn btn-primary min-h-[50px] w-full text-base">
          Continue with email
        </button>
        {g.available && (
          <>
            <OrDivider />
            {g.error && <Alert>{g.error}</Alert>}
            <GoogleButton busy={g.busy} onClick={() => void g.start()} />
          </>
        )}
        <p className="text-center text-sm text-slate">
          Already have an account? <Link to={paths.login} className="font-semibold text-blue-deep">Log in</Link>
        </p>
      </AuthLayout>
    );
  }

  const fieldErr = (name: string, local: boolean, msg: string) => server[name] || (tried && local ? msg : undefined);

  return (
    <AuthLayout aside={`signup-${role}`} mood="idle">
      <div className="flex flex-col gap-2">
        <button type="button" onClick={() => setStep("role")} className="flex cursor-pointer items-center gap-1 self-start text-[13px] font-semibold text-slate hover:text-navy">
          <ArrowLeft className="size-3.5" aria-hidden="true" />
          Step 2 of 2 · {role === "parent" ? "Parent account" : "Student account"}
        </button>
        <h1 className="text-[34px] font-extrabold tracking-[-0.02em]">Create your account</h1>
      </div>
      {error && <Alert>{error}</Alert>}
      <form onSubmit={submit} noValidate className="flex flex-col gap-4">
        <Field label="First name" autoComplete="given-name" value={first}
          onChange={(e) => { setFirst(e.target.value); setServer((s) => ({ ...s, first_name: "" })); }}
          error={fieldErr("first_name", !first.trim(), "Enter your first name")} />
        <Field label="Email" type="email" autoComplete="email" value={email}
          onChange={(e) => { setEmail(e.target.value); setServer((s) => ({ ...s, email: "" })); }}
          error={fieldErr("email", !emailOk(email), "Enter a valid email address")} />
        <Field label="Password" type="password" autoComplete="new-password" value={pw}
          onChange={(e) => { setPw(e.target.value); setServer((s) => ({ ...s, password: "" })); }}
          error={server.password || undefined}
          hint={<PasswordHint pw={pw} tried={tried} meter />} />
        {role === "student" && (
          <GradePicker grade={grade} setGrade={setGrade} error={server.grade} />
        )}
        <BirthPicker birth={birth} setBirth={(b) => { setBirth(b); setServer((s) => ({ ...s, birth_month: "", birth_year: "" })); }}
          error={birthError(birth, server, tried)} />
        <AgreeBox agree={agree} setAgree={setAgree} error={server.agree || (tried && !agree ? "Please accept the terms to continue" : "")} />
        <Submit busy={busy} busyLabel="Creating account…">Create account</Submit>
      </form>
    </AuthLayout>
  );
}

function RoleCard({ r, selected, onPick, Icon, iconBg, title, body }: {
  r: Role; selected: boolean; onPick: (r: Role) => void; Icon: typeof Users; iconBg: string; title: string; body: string;
}) {
  return (
    <button
      type="button"
      aria-pressed={selected}
      onClick={() => onPick(r)}
      className={`flex cursor-pointer items-center gap-4 rounded-2xl border-2 p-[18px] text-left text-navy transition ${
        selected ? "border-blue-deep bg-sky" : "border-line bg-white hover:border-slate-300"
      }`}
    >
      <span className={`grid size-12 shrink-0 place-items-center rounded-[14px] text-white ${iconBg}`}>
        <Icon className="size-6" aria-hidden="true" />
      </span>
      <span className="flex-1">
        <span className="block font-display text-lg font-bold">{title}</span>
        <span className="text-sm text-slate">{body}</span>
      </span>
    </button>
  );
}

function GradePicker({ grade, setGrade, error }: { grade: Grade; setGrade: (g: Grade) => void; error?: string }) {
  return (
    <fieldset className="flex flex-col gap-1.5">
      <legend className="mb-1.5 text-sm font-semibold">Grade</legend>
      <span className="flex flex-wrap gap-1.5">
        {GRADES.map((g) => (
          <button key={g} type="button" aria-pressed={grade === g} onClick={() => setGrade(g)}
            className={`min-h-11 min-w-11 cursor-pointer rounded-[10px] border px-3.5 py-2 text-sm font-semibold transition ${
              grade === g ? "border-blue-deep bg-sky text-blue-deep" : "border-line bg-white text-slate-600 hover:border-slate-300"
            }`}>
            {g}
          </button>
        ))}
      </span>
      {error && <span className="text-[13px] font-medium text-red-600">{error}</span>}
    </fieldset>
  );
}

function AgreeBox({ agree, setAgree, error }: { agree: boolean; setAgree: (v: boolean) => void; error?: string }) {
  return (
    <>
      <label className="flex min-h-11 cursor-pointer items-center gap-2.5 text-[13px] leading-normal text-slate-600">
        <input type="checkbox" checked={agree} onChange={(e) => setAgree(e.target.checked)} className="size-5 shrink-0 accent-blue-deep" />
        <span>
          I agree to the <a href={paths.terms} target="_blank" rel="noreferrer" className="text-blue-deep">Terms</a> and{" "}
          <a href={paths.privacy} target="_blank" rel="noreferrer" className="text-blue-deep">Privacy Policy</a>.
        </span>
      </label>
      {error && <span className="-mt-2 text-[13px] font-medium text-red-600">{error}</span>}
    </>
  );
}

// ---------- Google ----------

type GooglePending = { token: string; email: string; first_name: string };

function useGoogleSignIn() {
  const nav = useNavigate();
  const [params] = useSearchParams();
  const available = useGoogleAvailable();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [pending, setPending] = useState<GooglePending | null>(null);
  const [prompt, setPrompt] = useState<User | null>(null);

  // New accounts go to onboarding; returning ones go where they were headed. Google emails are already verified.
  // A returning account made before the age gate is asked for its details first.
  const go = (user: User, created: boolean) =>
    nav(created ? afterSignup(user.role) : safeNext(params.get("next")) ?? homeFor(user.role));
  const finish = (user: User, created: boolean) => (!created && user.needs_details ? setPrompt(user) : go(user, created));
  const proceed = () => prompt && go(prompt, false);

  async function start() {
    setBusy(true);
    setError("");
    try {
      const token = await googleIdToken();
      const r = await auth.google({ id_token: token });
      if ("user" in r) return finish(r.user, r.created);
      setPending({ token, email: r.email, first_name: r.first_name });
    } catch (e) {
      if (!(e instanceof GoogleCancelled)) {
        setError(e instanceof ApiError ? e.message : e instanceof Error ? e.message : "Google sign-in didn't go through.");
        AceEngine.emit("incorrect", { target: "auth" });
      }
    }
    setBusy(false);
  }

  return { available, busy, error, pending, setPending, start, finish, prompt, proceed };
}

function OrDivider() {
  return (
    <div className="flex items-center gap-3 text-[13px] text-slate-400">
      <span className="h-px flex-1 bg-line" />or<span className="h-px flex-1 bg-line" />
    </div>
  );
}

function GoogleButton({ busy, onClick }: { busy: boolean; onClick: () => void }) {
  return (
    <button type="button" onClick={onClick} disabled={busy} aria-busy={busy}
      className="btn btn-secondary min-h-12 w-full text-[15px] disabled:cursor-wait disabled:opacity-70">
      {busy ? "Waiting for Google…" : "Continue with Google"}
    </button>
  );
}

/** Shown when a Google email has no Aptora account yet: pick the account type (and grade) before it's created. */
function GoogleFinish({ pending, role: initialRole, onBack, onDone }: {
  pending: GooglePending; role?: Role; onBack: () => void; onDone: (user: User, created: boolean) => void;
}) {
  const [role, setRole] = useState<Role>(initialRole ?? "student");
  const [first, setFirst] = useState(pending.first_name);
  const [grade, setGrade] = useState<Grade>("11th");
  const [birth, setBirth] = useState<Birth>(NO_BIRTH);
  const [agree, setAgree] = useState(false);
  const [tried, setTried] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [server, setServer] = useState<FieldErrors>({});
  const [blocked, setBlocked] = useState(ageBlocked);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setTried(true);
    if (!first.trim() || !birth.birth_month || !birth.birth_year || !agree) return;
    setBusy(true);
    setError("");
    setServer({});
    try {
      const r = await auth.google({ id_token: pending.token, role, first_name: first.trim(), grade: role === "student" ? grade : "", agree, ...birth });
      if ("user" in r) return onDone(r.user, r.created);
      setError("Something went wrong. Please try again.");
    } catch (err) {
      if (isUnder13(err)) {
        rememberAgeBlock();
        return setBlocked(true);
      }
      const { message, fields } = errorOf(err);
      setServer(fields);
      if (!Object.keys(fields).length) setError(message);
    }
    setBusy(false);
  }

  if (blocked) return <AgeBlocked />;

  return (
    <AuthLayout aside={`signup-${role}`} mood={error ? "sad" : "idle"}>
      <div className="flex flex-col gap-2">
        <button type="button" onClick={onBack} className="flex cursor-pointer items-center gap-1 self-start text-[13px] font-semibold text-slate hover:text-navy">
          <ArrowLeft className="size-3.5" aria-hidden="true" />
          Back
        </button>
        <h1 className="text-[34px] font-extrabold tracking-[-0.02em]">Finish your account</h1>
        <p className="text-[15px] text-slate">
          Signing up with Google as <span className="font-semibold text-navy">{pending.email}</span>.
        </p>
      </div>
      {error && <Alert>{error}</Alert>}
      <form onSubmit={submit} noValidate className="flex flex-col gap-4">
        <fieldset className="flex flex-col gap-3">
          <legend className="mb-1.5 text-sm font-semibold">Account type</legend>
          <RoleCard r="student" selected={role === "student"} onPick={setRole} Icon={GraduationCap} iconBg="bg-blue-deep"
            title="I'm a student" body="Take the diagnostic and get a study plan" />
          <RoleCard r="parent" selected={role === "parent"} onPick={setRole} Icon={Users} iconBg="bg-navy"
            title="I'm a parent or guardian" body="Support your student and see their progress" />
        </fieldset>
        <Field label="First name" autoComplete="given-name" value={first}
          onChange={(e) => { setFirst(e.target.value); setServer((s) => ({ ...s, first_name: "" })); }}
          error={server.first_name || (tried && !first.trim() ? "Enter your first name" : undefined)} />
        {role === "student" && <GradePicker grade={grade} setGrade={setGrade} error={server.grade} />}
        <BirthPicker birth={birth} setBirth={(b) => { setBirth(b); setServer((s) => ({ ...s, birth_month: "", birth_year: "" })); }}
          error={birthError(birth, server, tried)} />
        <AgreeBox agree={agree} setAgree={setAgree} error={server.agree || (tried && !agree ? "Please accept the terms to continue" : "")} />
        <Submit busy={busy} busyLabel="Creating account…">Create account</Submit>
      </form>
    </AuthLayout>
  );
}

function Forgot() {
  const [email, setEmail] = useState("");
  const [tried, setTried] = useState(false);
  const [busy, setBusy] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState("");

  async function submit(e: FormEvent) {
    e.preventDefault();
    setTried(true);
    if (!emailOk(email)) return;
    setBusy(true);
    setError("");
    try {
      await auth.forgot(email.trim());
      setSent(true);
    } catch (err) {
      setError(errorOf(err).message);
    }
    setBusy(false);
  }

  return (
    <AuthLayout aside="forgot" mood="curious">
      <Heading title="Reset your password" sub="Enter your account email and we'll send a reset link." />
      {error && <Alert>{error}</Alert>}
      {sent ? (
        <div className="pop rounded-[14px] bg-sky p-4 text-sm leading-relaxed" role="status">
          If an account exists for <strong>{email.trim()}</strong>, a reset link is on its way. It expires in 30 minutes.
        </div>
      ) : (
        <form onSubmit={submit} noValidate className="flex flex-col gap-4">
          <Field label="Email" type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)}
            error={tried && !emailOk(email) ? "Enter a valid email address" : undefined} />
          <Submit busy={busy} busyLabel="Sending…">Send reset link</Submit>
        </form>
      )}
      <Link to={paths.login} className="text-center text-sm font-semibold text-blue-deep">Back to log in</Link>
    </AuthLayout>
  );
}

function Reset() {
  const [params] = useSearchParams();
  const uid = params.get("uid") ?? "";
  const token = params.get("token") ?? "";
  const [check, setCheck] = useState<{ email?: string; error?: string } | null>(null);
  const [pw, setPw] = useState("");
  const [pw2, setPw2] = useState("");
  const [tried, setTried] = useState(false);
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!uid || !token) return setCheck({ error: "This reset link is incomplete. Request a new one." });
    auth.resetCheck(uid, token).then((r) => setCheck({ email: r.email }), (err) => setCheck({ error: errorOf(err).message }));
  }, [uid, token]);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setTried(true);
    if (pw.length < 8 || pw !== pw2) return;
    setBusy(true);
    setError("");
    try {
      await auth.reset(uid, token, pw);
      setDone(true);
      AceEngine.emit("correct", { target: "auth" });
    } catch (err) {
      const { message, fields } = errorOf(err);
      setError(fields.password || message);
    }
    setBusy(false);
  }

  return (
    <AuthLayout aside="reset" mood={done ? "happy" : "encouraging"}>
      <Heading title="Choose a new password" sub={check?.email ? <>For {check.email}</> : undefined} />
      {check?.error ? (
        <>
          <Alert>{check.error}</Alert>
          <Link to={paths.forgot} className="btn btn-primary min-h-[50px] w-full">Request a new link</Link>
        </>
      ) : done ? (
        <>
          <div className="pop flex items-center gap-3 rounded-[14px] border border-green-200 bg-green-50 p-4 text-sm" role="status">
            <CircleCheck className="size-[22px] shrink-0 text-green-600" aria-hidden="true" />
            Password updated. You can log in now.
          </div>
          <Link to={paths.login} className="btn btn-primary min-h-[50px] w-full">Go to log in</Link>
        </>
      ) : (
        <>
          {error && <Alert>{error}</Alert>}
          <form onSubmit={submit} noValidate className="flex flex-col gap-4">
            <Field label="New password" type="password" autoComplete="new-password" value={pw} onChange={(e) => setPw(e.target.value)}
              aria-invalid={tried && pw.length < 8} hint={<PasswordHint pw={pw} tried={tried} />} />
            <Field label="Confirm password" type="password" autoComplete="new-password" value={pw2} onChange={(e) => setPw2(e.target.value)}
              error={tried && pw2 !== pw ? "Passwords don't match" : undefined} />
            <Submit busy={busy || !check} busyLabel={check ? "Updating…" : "Checking link…"}>Update password</Submit>
          </form>
        </>
      )}
    </AuthLayout>
  );
}

function CodeInput({ value, onChange, invalid }: { value: string; onChange: (v: string) => void; invalid: boolean }) {
  const refs = useRef<(HTMLInputElement | null)[]>([]);
  const digits = value.padEnd(6, " ").slice(0, 6).split("");
  const setAt = (i: number, d: string) => {
    const next = digits.slice();
    next[i] = d || " ";
    onChange(next.join("").replace(/\s+$/, ""));
  };
  return (
    <div className="grid grid-cols-6 gap-2" role="group" aria-label="6-digit verification code">
      {digits.map((d, i) => (
        <input
          key={i}
          ref={(el) => { refs.current[i] = el; }}
          value={d.trim()}
          inputMode="numeric"
          autoComplete={i === 0 ? "one-time-code" : "off"}
          maxLength={i === 0 ? 6 : 1}
          aria-label={`Digit ${i + 1}`}
          aria-invalid={invalid}
          autoFocus={i === 0}
          onFocus={(e) => e.target.select()}
          onChange={(e) => {
            const v = e.target.value.replace(/\D/g, "");
            if (v.length > 1) {
              // Pasted or autofilled code.
              onChange(v.slice(0, 6));
              refs.current[Math.min(v.length, 6) - 1]?.focus();
              return;
            }
            setAt(i, v);
            if (v) refs.current[i + 1]?.focus();
          }}
          onKeyDown={(e) => {
            if (e.key === "Backspace" && !d.trim() && i > 0) refs.current[i - 1]?.focus();
            if (e.key === "ArrowLeft" && i > 0) refs.current[i - 1]?.focus();
            if (e.key === "ArrowRight" && i < 5) refs.current[i + 1]?.focus();
          }}
          className={`h-[58px] w-full rounded-xl border-[1.5px] bg-white text-center font-display text-[26px] font-bold text-navy outline-none transition focus:border-blue-deep focus:ring-4 focus:ring-blue/20 ${
            invalid ? "border-red-500" : "border-slate-300"
          }`}
        />
      ))}
    </div>
  );
}

function Verify() {
  const nav = useNavigate();
  const { status, user } = useAuth();
  const [code, setCode] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [resent, setResent] = useState<"idle" | "sending" | "sent">("idle");

  if (status === "loading") return <AuthLayout aside="verify" mood="happy"><p className="text-slate">Loading…</p></AuthLayout>;
  if (!user) return <Navigate to={paths.login} replace />;
  if (user.email_verified && !busy) return <Navigate to={afterSignup(user.role)} replace />;

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (!/^\d{6}$/.test(code)) return setError("Enter all 6 digits.");
    setBusy(true);
    setError("");
    try {
      const verified = await auth.verify(code);
      AceEngine.emit("celebrate", { target: "auth" });
      setTimeout(() => nav(afterSignup(verified.role)), 900);
    } catch (err) {
      setError(errorOf(err).message);
      AceEngine.emit("incorrect", { target: "auth" });
      setBusy(false);
    }
  }

  async function resend() {
    setResent("sending");
    setError("");
    try {
      await auth.resend();
      setResent("sent");
    } catch (err) {
      setError(errorOf(err).message);
      setResent("idle");
    }
  }

  return (
    <AuthLayout aside="verify" mood="happy">
      <span className="grid size-16 place-items-center rounded-[18px] bg-sky text-blue-deep">
        <MailCheck className="size-8" aria-hidden="true" />
      </span>
      <Heading title="Check your email" sub={<>We sent a 6-digit code to <strong className="text-navy">{user.email}</strong>. Enter it to verify your account.</>} />
      {error && <Alert>{error}</Alert>}
      <form onSubmit={submit} className="flex flex-col gap-[22px]">
        <CodeInput value={code} onChange={(v) => { setCode(v); setError(""); }} invalid={!!error} />
        <Submit busy={busy} busyLabel="Verifying…">Verify and continue</Submit>
      </form>
      <p className="text-center text-sm text-slate">
        Didn't get it?{" "}
        {resent === "sent" ? (
          <span className="font-semibold text-blue-deep" role="status">Sent again. Check spam too.</span>
        ) : (
          <button type="button" onClick={resend} disabled={resent === "sending"} className="cursor-pointer font-semibold text-blue-deep disabled:opacity-60">
            {resent === "sending" ? "Sending…" : "Resend code"}
          </button>
        )}
      </p>
    </AuthLayout>
  );
}

export default function Auth({ view }: { view: AuthView }) {
  switch (view) {
    case "signup": return <Signup />;
    case "forgot": return <Forgot />;
    case "reset": return <Reset />;
    case "verify": return <Verify />;
    default: return <Login />;
  }
}
