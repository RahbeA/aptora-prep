import { useState } from "react";
import { ApiError } from "../../lib/api";
import { auth, detailsLater, setDetailsLater, updateUser, type User } from "../../lib/auth";
import { paths } from "../../routes";
import { Dialog } from "../ds/feedback";

const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const THIS_YEAR = new Date().getFullYear();
const YEARS = Array.from({ length: 100 }, (_, i) => THIS_YEAR - i);

/**
 * In the app: asks for birth month and year (once) and acceptance of the current terms whenever
 * `user.needs_details` is set. "Not now" hides it for this browser session; it never blocks the app.
 * Same rules as the prompt after login (pages/Auth.tsx); the server decides everything.
 */
export function DetailsNudge({ user }: { user: User }) {
  const [later, setLater] = useState(detailsLater);
  const [month, setMonth] = useState("");
  const [year, setYear] = useState("");
  const [agree, setAgree] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [closed, setClosed] = useState("");
  const askBirth = user.needs_birth !== false;
  if (!user.needs_details || later) return null;

  const notNow = () => {
    setDetailsLater();
    setLater(true);
  };
  const save = async () => {
    if ((askBirth && (!month || !year)) || !agree) return setError(askBirth ? "Choose your birth month and year, and accept the terms." : "Please accept the terms to continue.");
    setBusy(true);
    setError("");
    try {
      await auth.details(askBirth ? { birth_month: Number(month), birth_year: Number(year), agree } : { agree });
    } catch (e) {
      if (e instanceof ApiError && e.fields.code === "under_13_closed") setClosed(e.message);
      else setError(e instanceof ApiError ? Object.values(e.fields).find((v) => v && v !== e.fields.code) || e.message : "Couldn't save. Try again.");
    }
    setBusy(false);
  };

  if (closed) {
    return (
      <Dialog open title="This account is closed" onClose={() => updateUser(null)}
        actions={<button type="button" onClick={() => updateUser(null)} className="btn btn-primary btn-sm">OK</button>}>
        {closed}
      </Dialog>
    );
  }
  return (
    <Dialog open title="One quick thing" onClose={notNow}
      actions={<>
        <button type="button" onClick={notNow} className="btn btn-secondary btn-sm">Not now</button>
        <button type="button" onClick={save} disabled={busy} aria-busy={busy} className="btn btn-primary btn-sm">Save</button>
      </>}>
      <p>{askBirth ? "We now ask everyone for their birth month and year, and to accept our Terms and Privacy Policy." : "Our Terms and Privacy Policy have changed. Please review and accept them."}</p>
      {askBirth && (
        <span className="mt-3 grid grid-cols-[3fr_2fr] gap-2">
          <label className="sr-only" htmlFor="nudge-m">Birth month</label>
          <select id="nudge-m" className="input" value={month} onChange={(e) => setMonth(e.target.value)}>
            <option value="">Month</option>
            {MONTHS.map((m, i) => <option key={m} value={i + 1}>{m}</option>)}
          </select>
          <label className="sr-only" htmlFor="nudge-y">Birth year</label>
          <select id="nudge-y" className="input" value={year} onChange={(e) => setYear(e.target.value)}>
            <option value="">Year</option>
            {YEARS.map((y) => <option key={y} value={y}>{y}</option>)}
          </select>
        </span>
      )}
      <label className="mt-3 flex items-start gap-2.5 text-[13px] leading-normal">
        <input type="checkbox" checked={agree} onChange={(e) => setAgree(e.target.checked)} className="mt-0.5 size-4 shrink-0 accent-blue-deep" />
        <span>
          I agree to the <a href={paths.terms} target="_blank" rel="noreferrer" className="text-blue-deep">Terms</a> and{" "}
          <a href={paths.privacy} target="_blank" rel="noreferrer" className="text-blue-deep">Privacy Policy</a>.
        </span>
      </label>
      {error && <p role="alert" className="mt-2 text-xs font-medium text-red-600">{error}</p>}
    </Dialog>
  );
}
