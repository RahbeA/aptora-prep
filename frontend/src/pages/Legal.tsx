import { Check } from "lucide-react";
import { useState, type FormEvent } from "react";
import { NavLink } from "react-router";
import { PublicPage } from "../components/PublicPage";
import { contactTopics, legalUpdated, privacy, terms } from "../content/legal";
import { api, ApiError, type FieldErrors } from "../lib/api";
import { paths } from "../routes";

export type LegalPage = "terms" | "privacy" | "contact";

const emailOk = (e: string) => /.+@.+\..+/.test(e.trim());

function Doc({ title, sections }: { title: string; sections: { h: string; p: string }[] }) {
  return (
    <article className="flex flex-col gap-[18px] leading-[1.75] text-slate-700">
      <h1 className="text-[44px] font-extrabold tracking-[-0.025em] text-navy">{title}</h1>
      <p className="text-sm text-slate">{legalUpdated}</p>
      {sections.map((s) => (
        <section key={s.h} className="flex flex-col gap-1.5">
          <h2 className="mt-3 text-[21px] font-bold text-navy">{s.h}</h2>
          <p>{s.p}</p>
        </section>
      ))}
    </article>
  );
}

function Contact() {
  const [form, setForm] = useState({ name: "", email: "", topic: contactTopics[0] as string, message: "" });
  const [tried, setTried] = useState(false);
  const [busy, setBusy] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState("");
  const [server, setServer] = useState<FieldErrors>({});
  const set = (k: keyof typeof form) => (e: { target: { value: string } }) => {
    setForm((f) => ({ ...f, [k]: e.target.value }));
    setServer((s) => ({ ...s, [k]: "" }));
  };

  async function submit(e: FormEvent) {
    e.preventDefault();
    setTried(true);
    if (!form.name.trim() || !emailOk(form.email) || !form.message.trim()) return;
    setBusy(true);
    setError("");
    try {
      await api("contact/", form);
      setSent(true);
    } catch (err) {
      if (err instanceof ApiError) {
        setServer(err.fields);
        if (!Object.keys(err.fields).length) setError(err.message);
      } else setError("Something went wrong. Please try again.");
    }
    setBusy(false);
  }

  const err = (k: string, bad: boolean, msg: string) => server[k] || (tried && bad ? msg : "");
  const nameErr = err("name", !form.name.trim(), "Enter your name");
  const emailErr = err("email", !emailOk(form.email), "Enter a valid email address");
  const messageErr = err("message", !form.message.trim(), "Write a message");

  return (
    <div className="flex flex-col gap-5">
      <h1 className="text-[44px] font-extrabold tracking-[-0.025em]">Contact us</h1>
      <p className="text-[17px] leading-relaxed text-slate">We reply within one business day. For account issues, include the email you signed up with.</p>
      {sent ? (
        <div className="pop flex items-center gap-3.5 rounded-2xl border border-green-200 bg-green-50 p-5" role="status">
          <span className="grid size-9 shrink-0 place-items-center rounded-full bg-green-600 text-white"><Check className="size-5" strokeWidth={3} aria-hidden="true" /></span>
          <div>
            <p className="font-bold">Message sent</p>
            <p className="mt-0.5 text-sm text-slate-600">We'll reply to {form.email.trim()} within one business day.</p>
          </div>
        </div>
      ) : (
        <form onSubmit={submit} noValidate className="flex flex-col gap-4">
          {error && <p role="alert" className="rounded-xl border border-red-200 bg-red-50 px-3.5 py-3 text-sm text-red-700">{error}</p>}
          <div className="flex flex-wrap gap-4">
            <label className="flex flex-[1_1_220px] flex-col gap-1.5 text-sm font-semibold">
              Name
              <input className="input" autoComplete="name" value={form.name} onChange={set("name")} aria-invalid={!!nameErr} />
              {nameErr && <span className="text-[13px] font-medium text-red-600">{nameErr}</span>}
            </label>
            <label className="flex flex-[1_1_220px] flex-col gap-1.5 text-sm font-semibold">
              Email
              <input className="input" type="email" autoComplete="email" value={form.email} onChange={set("email")} aria-invalid={!!emailErr} />
              {emailErr && <span className="text-[13px] font-medium text-red-600">{emailErr}</span>}
            </label>
          </div>
          <label className="flex flex-col gap-1.5 text-sm font-semibold">
            Topic
            <select className="input" value={form.topic} onChange={set("topic")}>
              {contactTopics.map((t) => <option key={t}>{t}</option>)}
            </select>
          </label>
          <label className="flex flex-col gap-1.5 text-sm font-semibold">
            Message
            <textarea rows={5} value={form.message} onChange={set("message")} aria-invalid={!!messageErr} maxLength={5000}
              className="input h-auto! resize-y py-3 leading-relaxed" />
            {messageErr && <span className="text-[13px] font-medium text-red-600">{messageErr}</span>}
          </label>
          <button type="submit" disabled={busy} aria-busy={busy} className="btn btn-primary self-start px-[22px]">{busy ? "Sending…" : "Send message"}</button>
        </form>
      )}
    </div>
  );
}

/** /terms, /privacy, /contact. */
export default function Legal({ page }: { page: LegalPage }) {
  const link = ({ isActive }: { isActive: boolean }) =>
    `rounded-[9px] px-3 py-[9px] text-sm font-semibold ${isActive ? "bg-sky text-blue-deep" : "text-slate-600 hover:bg-slate-50"}`;
  return (
    <PublicPage>
      <div className="mx-auto flex max-w-[1100px] flex-wrap items-start gap-12 px-6 pb-24 pt-14">
        <nav aria-label="Legal" className="flex flex-[0_0_200px] flex-col gap-0.5">
          <NavLink to={paths.terms} className={link}>Terms of Service</NavLink>
          <NavLink to={paths.privacy} className={link}>Privacy Policy</NavLink>
          <NavLink to={paths.contact} className={link}>Contact</NavLink>
        </nav>
        <div className="min-w-0 max-w-[720px] flex-[1_1_520px]">
          {page === "contact" ? <Contact /> : <Doc title={page === "privacy" ? "Privacy Policy" : "Terms of Service"} sections={page === "privacy" ? privacy : terms} />}
        </div>
      </div>
    </PublicPage>
  );
}
