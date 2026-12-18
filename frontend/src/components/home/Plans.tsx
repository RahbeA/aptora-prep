import { Check, Clock } from "lucide-react";
import type { ReactNode } from "react";
import { Link } from "react-router";
import { LAUNCHED, paths } from "../../routes";

/**
 * Launch pricing (LAUNCH_PLAN §2.4): Free, and Pro at $25/mo with the price locked while subscribed.
 * The first 100 waitlist signups (the Founding 100) get Pro for good. No trial, no Family plan, no test-date pass.
 * Payments aren't live, so no button here may take money: CTAs go to the waitlist (before launch) or signup.
 */
export const PRO_PRICE = "$25";

/** Only features that work in the app today. Check the code before adding a line. */
export const freeFeatures = [
  "ACT and SAT diagnostics with an Aptora score",
  "Lessons with worked examples and checks",
  "Practice questions with explanations",
  "Mistake review and flashcards from your misses",
  "13 skill games, plus a daily game",
  "Streaks, achievements and a daily goal",
  "A free parent account, if you choose to connect one",
];

/**
 * What Pro adds. `live: false` lines show as "Planned for launch" until the code exists:
 * flip them when T1 (full-length test runner) and B1 (server-side Pro gating) merge.
 */
export const proFeatures: { text: string; live: boolean }[] = [
  { text: "Everything in Free", live: true },
  // Set live: true once B1 lands (with T1's runner); until then it shows "Planned for launch".
  { text: "All 20 full-length ACT practice tests (Free includes the first)", live: false },
  { text: "Every course unit, including the ones Free keeps locked", live: false },
  { text: `${PRO_PRICE} a month, locked in for as long as you stay subscribed`, live: true },
];

/** Before launch "/" is the waitlist page, so its form is at /#waitlist. Plan buttons only point there before launch. */
const waitlistHref = "/#waitlist";

/**
 * A sign-up CTA that follows LAUNCHED: before launch it goes to the waitlist form with `waitlistLabel`,
 * after launch to `to` (a signup path) with `children`.
 */
export function LaunchLink({ to, className, waitlistLabel, children }: { to: string; className: string; waitlistLabel: ReactNode; children: ReactNode }) {
  return LAUNCHED ? <Link to={to} className={className}>{children}</Link> : <a href={waitlistHref} className={className}>{waitlistLabel}</a>;
}

function Feature({ text, live = true }: { text: string; live?: boolean }) {
  return (
    <li className="flex gap-2.5">
      {live ? (
        <Check className="mt-px size-[17px] shrink-0 text-blue-deep" aria-hidden="true" />
      ) : (
        <Clock className="mt-px size-[17px] shrink-0 text-slate-400" aria-hidden="true" />
      )}
      <span>
        {text}
        {!live && <span className="ml-1.5 whitespace-nowrap rounded-md bg-slate-100 px-1.5 py-0.5 text-[11px] font-semibold text-slate">Planned for launch</span>}
      </span>
    </li>
  );
}

function Cta({ to, primary, children }: { to: string; primary?: boolean; children: string }) {
  const cls = `btn ${primary ? "btn-primary" : "btn-secondary"} w-full`;
  // Hash links (/#waitlist) need a plain anchor so the browser scrolls to the form.
  return to.includes("#") ? <a href={to} className={cls}>{children}</a> : <Link to={to} className={cls}>{children}</Link>;
}

/** Free and Pro side by side, plus the Founding 100 offer. Used on /pricing and on the landing pages. */
export function PlanCards({ headingLevel = 2 }: { headingLevel?: 2 | 3 }) {
  const H = `h${headingLevel}` as "h2" | "h3";
  const price = "font-display text-5xl font-extrabold tracking-[-0.02em]";
  const per = "font-sans text-base font-medium text-slate";
  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-stretch gap-4 text-left">
        <div className="flex flex-[1_1_300px] flex-col gap-[18px] rounded-[20px] border border-line bg-white p-7">
          <div>
            <H className="text-[22px] font-bold">Free</H>
            <p className="mt-1.5 text-sm text-slate">Everything you need to start studying.</p>
          </div>
          <p className={price}>$0</p>
          <Cta to={LAUNCHED ? paths.signup : waitlistHref}>{LAUNCHED ? "Create free account" : "Join the waitlist"}</Cta>
          <ul className="flex flex-col gap-2.5 text-sm">
            {freeFeatures.map((t) => <Feature key={t} text={t} />)}
          </ul>
        </div>
        <div className="flex flex-[1_1_300px] flex-col gap-[18px] rounded-[20px] border-2 border-blue-deep bg-white p-7 shadow-[0_24px_50px_-28px_rgba(37,99,235,0.5)]">
          <div>
            <H className="text-[22px] font-bold">Pro</H>
            <p className="mt-1.5 text-sm text-slate">For students who want everything Aptora offers.</p>
          </div>
          <p className={price}>{PRO_PRICE}<span className={per}> / month</span></p>
          <Cta to={LAUNCHED ? paths.signup : waitlistHref} primary>{LAUNCHED ? "Create an account" : "Join the waitlist"}</Cta>
          <ul className="flex flex-col gap-2.5 text-sm">
            {proFeatures.map((f) => <Feature key={f.text} text={f.text} live={f.live} />)}
          </ul>
        </div>
      </div>
      <div className="sheet-dark flex flex-wrap items-center justify-between gap-4 rounded-[20px] bg-navy p-6 text-left text-white">
        <div className="flex max-w-[640px] flex-col gap-1.5">
          <span className="text-xs font-bold uppercase tracking-[0.08em] text-blue-300">Founding 100</span>
          <p className="font-display text-xl font-bold">The first 100 people on the waitlist get Pro free, for good, while spots remain.</p>
          <p className="text-sm text-slate-300">Create your account with the same email you joined with, and Pro is on us. No card needed.</p>
        </div>
        {!LAUNCHED && (
          <a href={waitlistHref} className="btn min-h-[48px] bg-white px-5 font-bold text-navy hover:bg-sky">Join the waitlist</a>
        )}
      </div>
      <p className="text-[13px] text-slate">
        Prices in USD. Paid plans aren't open yet, so there's nothing to pay today. There's no free trial: the Free plan is free for as long as you use it.
      </p>
    </div>
  );
}
