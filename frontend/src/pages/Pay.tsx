import { CircleCheck } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router";
import { LogoMark } from "../components/Logo";
import { useTitle } from "../components/learn/bits";
import { ApiError } from "../lib/api";
import { useAuth } from "../lib/auth";
import { askApi, forgetPayToken, payToken, priceLabel, stashPayToken, type PayPreview } from "../lib/billing";
import { homeFor, paths } from "../routes";

/**
 * B2: a parent opens the link their student made, signs in or creates a parent account, and pays
 * through Stripe Checkout. Pro starts for the student when Stripe's verified webhook arrives.
 */
export default function Pay() {
  useTitle("Pay for Aptora Pro");
  // Move the token out of the URL before anything else runs (see stashPayToken).
  const [token] = useState(() => stashPayToken() ?? payToken() ?? "");
  const { status, user } = useAuth();
  // Back from Checkout but the token is gone (storage blocked and the page reloaded): the payment itself
  // doesn't need it, so thank them and point to where Pro shows up.
  const [params] = useSearchParams();
  const backPaid = !token && params.get("checkout") === "success";
  return (
    <main id="main" className="flex min-h-svh flex-col items-center justify-center gap-5 bg-canvas px-5 py-14">
      <Link to={paths.home} aria-label="Aptora home"><LogoMark className="h-8 w-auto text-navy" /></Link>
      <section className="flex w-full max-w-[460px] flex-col gap-4 rounded-2xl border border-line bg-white p-6">
        {status === "loading" ? <div className="h-24 animate-pulse rounded-xl bg-slate-100" />
          : backPaid ? <Notice title="Thanks!">Pro turns on for your student as soon as Stripe confirms your payment. This takes a few seconds. You'll find the subscription in your <Link to={`${paths.parentSettings}#subscription`} className="font-semibold">parent settings</Link>.</Notice>
          : !token ? <Notice title="Open the link again">This page needs the link your student sent you. Open it again from their message, on this device, and you'll come straight back here.</Notice>
            : !user ? <SignedOut />
              : !user.email_verified ? <Notice title="Verify your email first">Finish verifying your email, then open the link again if this page doesn't come back by itself. <Link to={paths.verify} className="font-semibold">Verify now</Link></Notice>
                : <Preview token={token} home={homeFor(user.role)} />}
      </section>
    </main>
  );
}

function SignedOut() {
  // The token waits in sessionStorage; only the bare path goes in ?next=.
  const next = encodeURIComponent(paths.pay);
  return (
    <>
      <h1 className="text-2xl font-extrabold">Your student asked you to pay for Aptora Pro</h1>
      <p className="text-sm leading-relaxed text-slate-600">Sign in to your parent account, or create a free one, to see their note and pay. If you finish on another device, open the link again there.</p>
      <div className="flex flex-col gap-2">
        <Link to={`${paths.login}?next=${next}`} className="btn btn-primary min-h-[48px]">Log in</Link>
        <Link to={`${paths.signup}?role=parent&next=${next}`} className="btn btn-secondary min-h-[48px]">Create a parent account</Link>
      </div>
    </>
  );
}

function Notice({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <>
      <h1 className="text-2xl font-extrabold">{title}</h1>
      <p className="text-sm leading-relaxed text-slate-600">{children}</p>
    </>
  );
}

function Preview({ token, home }: { token: string; home: string }) {
  const [params, setParams] = useSearchParams();
  const [d, setD] = useState<PayPreview | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [waiting, setWaiting] = useState(false);
  const timer = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    askApi.preview(token).then(setD).catch((e) => setError(e instanceof ApiError ? e.message : "Couldn't open this link. Try again."));
    return () => {
      if (timer.current) clearInterval(timer.current);
      timer.current = null;
    };
  }, [token]);

  // Back from Checkout: wait for Stripe's webhook to turn Pro on for the student.
  const result = params.get("checkout");
  useEffect(() => {
    if (result !== "success" || timer.current) return;
    const next = new URLSearchParams(params);
    next.delete("checkout");
    setParams(next, { replace: true });
    setWaiting(true);
    let tries = 0;
    timer.current = setInterval(async () => {
      tries += 1;
      const now = await askApi.preview(token).catch(() => null);
      if (now) setD(now);
      if (now?.student_has_pro || tries >= 20) {
        if (timer.current) clearInterval(timer.current);
        timer.current = null;
        setWaiting(false);
      }
    }, 2000);
  }, [result]); // eslint-disable-line react-hooks/exhaustive-deps

  const pay = async () => {
    setBusy(true);
    setError("");
    try {
      window.location.assign((await askApi.checkout(token)).url);
    } catch (e) {
      // Their own earlier checkout for this link is still open: go back to it.
      const open = e instanceof ApiError && e.status === 409 && e.fields.code === "checkout_open" ? e.fields.url : "";
      if (open && open.startsWith("https://checkout.stripe.com/")) {
        window.location.assign(open);
        return;
      }
      setError(e instanceof ApiError ? e.message : "Couldn't open the payment page. Try again.");
      setBusy(false);
    }
  };

  const done = !!d && !waiting && (d.student_has_pro || d.status !== "open");
  useEffect(() => {
    if (done || (error && !d)) forgetPayToken();
  }, [done, error, d]);

  if (error && !d) return <Notice title="This link doesn't work">{error}</Notice>;
  if (!d) return <div className="h-24 animate-pulse rounded-xl bg-slate-100" />;
  if (d.student_has_pro) {
    return (
      <>
        <h1 className="flex items-center gap-2 text-2xl font-extrabold"><CircleCheck className="size-6 text-green-600" aria-hidden="true" />{d.student} has Pro</h1>
        <p className="text-sm text-slate-600">{d.paid_by_you ? "Thanks for paying. You can manage or cancel the subscription in your parent settings." : "Nothing to pay here."}</p>
        <Link to={d.paid_by_you ? `${paths.parentSettings}#subscription` : home} className="btn btn-secondary min-h-[48px]">{d.paid_by_you ? "Parent settings" : "Continue"}</Link>
      </>
    );
  }
  if (waiting) return <Notice title="Thanks!">Pro turns on for {d.student} as soon as Stripe confirms your payment. This takes a few seconds.</Notice>;
  if (d.status !== "open") {
    return <Notice title="This link doesn't work anymore">{d.status === "paid" ? "It was already used." : `It ${d.status === "expired" ? "expired" : "was turned off"}.`} Ask {d.student ?? "your student"} to send a new one.</Notice>;
  }
  if (!d.is_parent) return <Notice title="Open this with a parent account">This link is for a student's parent or guardian. Sign in with a parent account to pay.</Notice>;
  return (
    <>
      <h1 className="text-2xl font-extrabold">{d.student} asked you to pay for Aptora Pro</h1>
      {d.note && (
        <blockquote className="whitespace-pre-line rounded-xl bg-sky/60 px-4 py-3 text-[15px] leading-relaxed text-navy">
          <span className="sr-only">Note from {d.student}: </span>{d.note}
        </blockquote>
      )}
      <p className="text-sm leading-relaxed text-slate-600">
        Pro is {priceLabel(d.price)} for {d.student}'s account, paid by you. You can cancel any time in your parent settings, and Pro stays on until the end of the paid month. You don't need to be connected to {d.student} to pay, and paying doesn't connect you or show you their progress.
      </p>
      {error && <p role="alert" className="text-sm font-medium text-red-600">{error}</p>}
      {d.available
        ? <button type="button" onClick={pay} disabled={busy} aria-busy={busy} className="btn btn-primary min-h-[48px]">Pay with Stripe</button>
        : <p className="text-sm font-semibold text-navy">Payments aren't available yet.</p>}
    </>
  );
}
