import { AlertCircle, Loader2 } from "lucide-react";
import { useEffect, useId, useRef, useState, type FormEvent } from "react";
import { track } from "../../lib/analytics";
import { setJoined, useJoined } from "../../lib/hooks";
import type { ContentSource } from "../../lib/source";
import { joinWaitlist, SignupError, type FieldErrors, type Role } from "../../lib/waitlist";
import { WaitlistSuccess } from "./WaitlistSuccess";

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const ROLES: { value: Role; label: string }[] = [
  { value: "student", label: "Student" },
  { value: "parent", label: "Parent" },
  { value: "educator", label: "Educator" },
];

export function WaitlistForm({
  location,
  submitLabel = "Join the Waitlist",
  compact = false,
  source,
}: {
  location: string;
  /** Content this form sits at the end of, stored with the signup. */
  source?: ContentSource;
  submitLabel?: string;
  /** One row on wide screens, Student or Parent picker on top. Used in the hero. */
  compact?: boolean;
}) {
  const id = useId();
  const joined = useJoined();
  const [firstName, setFirstName] = useState("");
  const [email, setEmail] = useState("");
  const [role, setRole] = useState<Role>("");
  const [honeypot, setHoneypot] = useState("");
  const [errors, setErrors] = useState<FieldErrors>({});
  const [formError, setFormError] = useState("");
  const [loading, setLoading] = useState(false);
  // Stays disabled until React is running, so a pre-rendered form can't submit natively.
  const [ready, setReady] = useState(false);
  const inFlight = useRef(false);
  const started = useRef(false);

  useEffect(() => setReady(true), []);

  if (joined) return <WaitlistSuccess firstName={joined.firstName} role={joined.role} />;

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (inFlight.current) return;
    const next: FieldErrors = {};
    if (!firstName.trim()) next.firstName = "Enter your first name.";
    if (!EMAIL.test(email.trim())) next.email = "Enter an email like name@example.com.";
    setErrors(next);
    setFormError("");
    if (next.firstName || next.email) {
      const first = next.firstName ? "firstName" : "email";
      e.currentTarget.querySelector<HTMLInputElement>(`input[name=${first}]`)?.focus();
      return;
    }
    inFlight.current = true;
    setLoading(true);
    try {
      await joinWaitlist({ firstName, email, role, location, honeypot, source });
      track("waitlist_signup_success", { location, role: role || "unspecified", content: source?.content ?? "" });
      setJoined({ firstName: firstName.trim(), role });
    } catch (err) {
      const error = err instanceof SignupError ? err : new SignupError("Something went wrong. Please try again.");
      setErrors(error.fields);
      setFormError(error.message);
    } finally {
      inFlight.current = false;
      setLoading(false);
    }
  }

  const field = (name: "firstName" | "email", label: string, value: string, set: (v: string) => void) => (
    <div className="min-w-0">
      <label htmlFor={`${id}-${name}`} className={compact ? "sr-only" : "mb-1.5 block text-sm font-semibold text-navy"}>
        {label}
      </label>
      <input
        id={`${id}-${name}`}
        name={name}
        className="input"
        type={name === "email" ? "email" : "text"}
        autoComplete={name === "email" ? "email" : "given-name"}
        placeholder={compact ? (role === "parent" ? `Your ${label.toLowerCase()}` : label) : name === "email" ? "you@example.com" : "Your first name"}
        maxLength={name === "email" ? 254 : 80}
        value={value}
        onChange={(e) => {
          set(e.target.value);
          if (errors[name]) setErrors({ ...errors, [name]: undefined });
        }}
        aria-invalid={Boolean(errors[name])}
        aria-describedby={errors[name] ? `${id}-${name}-error` : undefined}
        required
      />
      {errors[name] && (
        <p id={`${id}-${name}-error`} className="mt-1.5 text-sm text-red-700">
          {errors[name]}
        </p>
      )}
    </div>
  );

  const rolePicker = (
    <fieldset className={`flex flex-wrap items-center gap-2 ${compact ? "mb-3 justify-center" : "mt-3"}`}>
      <legend className={compact ? "sr-only" : "float-left mr-1 py-1.5 text-sm text-slate"}>
        I am a<span className="sr-only"> (optional)</span>
      </legend>
      {ROLES.filter((r) => !compact || r.value !== "educator").map((r) => (
        <label key={r.value} className="chip">
          <input
            type="radio"
            name={`${id}-role`}
            className="sr-only"
            checked={role === r.value}
            onChange={() => setRole(r.value)}
            onClick={() => role === r.value && setRole("")}
          />
          {compact ? `I'm a ${r.label.toLowerCase()}` : r.label}
        </label>
      ))}
    </fieldset>
  );

  const button = (
    <button type="submit" className={`btn btn-primary w-full text-base ${compact ? "md:w-auto" : "mt-4"}`} disabled={!ready || loading}>
      {loading ? (
        <>
          <Loader2 className="size-5 animate-spin" aria-hidden="true" /> Joining
        </>
      ) : (
        submitLabel
      )}
    </button>
  );

  return (
    <form
      onSubmit={submit}
      method="post"
      noValidate
      aria-label="Join the Aptora waitlist"
      onFocus={() => {
        if (!started.current) {
          started.current = true;
          track("waitlist_form_start", { location });
        }
      }}
      className="text-left"
    >
      {compact && rolePicker}
      <div className={compact ? "grid items-start gap-2.5 md:grid-cols-[1fr_1.35fr_auto]" : "grid gap-3 sm:grid-cols-[2fr_3fr]"}>
        {field("firstName", "First name", firstName, setFirstName)}
        {field("email", "Email address", email, setEmail)}
        {compact && button}
      </div>

      {!compact && rolePicker}


      <div aria-hidden="true" className="absolute -left-[9999px] h-px w-px overflow-hidden">
        <label>
          Company
          <input name="company" tabIndex={-1} autoComplete="off" value={honeypot} onChange={(e) => setHoneypot(e.target.value)} />
        </label>
      </div>

      {formError && (
        <p role="alert" className="mt-3 flex gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-800">
          <AlertCircle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
          {formError}
        </p>
      )}

      {!compact && button}
      <p className={`text-center text-xs text-slate ${compact ? "mt-3" : "mt-2"}`}>
        By joining, you agree to our <a className="underline" href="/privacy">Privacy Policy</a>. Ages 13 and up.
      </p>
    </form>
  );
}
