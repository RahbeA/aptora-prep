import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router";
import { ApiError } from "../../lib/api";
import { loadSession } from "../../lib/auth";
import { askApi, billingApi, priceLabel, type AskRequest, type Billing } from "../../lib/billing";
import { useLoad } from "../../lib/courses";
import { paths } from "../../routes";
import { useToast } from "../ds/feedback";

/** Plan and billing on the student settings page. Pro comes from Founding 100 or a Stripe subscription;
 * the server decides (accounts.entitlements.has_pro). Checkout never grants Pro: the webhook does. */
export function SubscriptionCard({ Card }: { Card: (p: { title: string; id?: string; children: React.ReactNode }) => React.ReactNode }) {
  const toast = useToast();
  const [params, setParams] = useSearchParams();
  const { data, error, reload } = useLoad("billing", billingApi.status);
  const [fresh, setFresh] = useState<Billing | null>(null);
  const [busy, setBusy] = useState(false);
  const [waiting, setWaiting] = useState(false);
  const b = fresh ?? data;

  // Back from Checkout: Pro starts when Stripe's webhook arrives, usually within seconds.
  const result = params.get("checkout");
  const timer = useRef<ReturnType<typeof setInterval> | null>(null);
  useEffect(() => () => {
    if (timer.current) clearInterval(timer.current);
    timer.current = null;
  }, []);
  useEffect(() => {
    if (!result) return;
    const next = new URLSearchParams(params);
    next.delete("checkout");
    setParams(next, { replace: true, preventScrollReset: true });
    if (result !== "success" || timer.current) return;
    setWaiting(true);
    let tries = 0;
    timer.current = setInterval(async () => {
      tries += 1;
      const now = await billingApi.status().catch(() => null);
      if (now) setFresh(now);
      if (now?.pro || tries >= 20) {
        if (timer.current) clearInterval(timer.current);
        timer.current = null;
        setWaiting(false);
        if (now?.pro) {
          await loadSession(true);
          toast.show({ tone: "dark", text: "You're on Pro" });
        }
      }
    }, 2000);
  }, [result]); // eslint-disable-line react-hooks/exhaustive-deps

  const go = async (fn: () => Promise<{ url: string }>) => {
    setBusy(true);
    try {
      window.location.assign((await fn()).url);
    } catch (e) {
      // A checkout is already open (double click, another tab): go back to that one instead of a new one.
      const open = e instanceof ApiError && e.status === 409 && e.fields.code === "checkout_open" ? e.fields.url : "";
      if (open && open.startsWith("https://checkout.stripe.com/")) {
        window.location.assign(open);
        return;
      }
      toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't open the payment page. Try again." });
      setBusy(false);
    }
  };
  const date = (iso: string | null) => (iso ? new Date(iso).toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" }) : "");

  return (
    <Card title="Subscription" id="subscription">
      {error ? (
        <p className="text-sm text-slate">Couldn't load your plan. <button type="button" onClick={reload} className="cursor-pointer font-semibold text-blue-deep">Try again</button></p>
      ) : !b ? (
        <div className="h-12 animate-pulse rounded-xl bg-slate-100" />
      ) : (
        <div className="flex flex-wrap items-center justify-between gap-3">
          {b.source === "founding_100" ? (
            <p className="text-sm text-slate-600"><strong className="text-navy">Pro, free for good.</strong> You were one of the first 100 people on the waitlist.</p>
          ) : b.pro ? (
            <>
              {/* The subscriber's own price, never today's configured one; none shown if Stripe didn't send it. */}
              <p className="text-sm text-slate-600"><strong className="text-navy">Pro{b.subscribed_price ? `, ${priceLabel(b.subscribed_price)}` : ""}.</strong>{" "}
                {b.paid_by ? `Paid by ${b.paid_by}. ` : ""}
                {b.cancel_at_period_end ? `Cancelled. Pro stays on until ${date(b.current_period_end)}.` : b.current_period_end ? `Renews ${date(b.current_period_end)}.` : ""}
                {!b.cancel_at_period_end && b.subscribed_price && ` Your price stays ${priceLabel(b.subscribed_price)} while you stay subscribed.`}</p>
              {b.can_manage && <button type="button" disabled={busy} onClick={() => go(billingApi.portal)} className="btn btn-secondary btn-sm">Manage subscription</button>}
            </>
          ) : waiting ? (
            <p role="status" className="text-sm text-slate-600"><strong className="text-navy">Thanks!</strong> Pro turns on as soon as Stripe confirms your payment.</p>
          ) : (
            <>
              <p className="text-sm text-slate-600"><strong className="text-navy">Free plan.</strong>{b.available ? ` Pro is ${priceLabel(b.price)}. Cancel any time. Your price stays ${priceLabel(b.price)} while you stay subscribed.` : " Paid plans aren't available yet."}</p>
              {b.available
                ? <button type="button" disabled={busy} aria-busy={busy} onClick={() => go(billingApi.checkout)} className="btn btn-primary btn-sm">Upgrade to Pro</button>
                : <Link to={paths.pricing} className="btn btn-secondary btn-sm">See plans</Link>}
              {b.can_manage && <button type="button" disabled={busy} onClick={() => go(billingApi.portal)} className="cursor-pointer text-[13px] font-semibold text-blue-deep">Billing history</button>}
            </>
          )}
        </div>
      )}
      {b && !b.pro && !waiting && b.available && <AskParent />}
    </Card>
  );
}

/** B2: the student makes a link with a short note for a parent to pay. The link is shown once. */
function AskParent() {
  const toast = useToast();
  const { data } = useLoad("billing-ask", askApi.get);
  const [req, setReq] = useState<AskRequest | null | undefined>(undefined);
  const [open, setOpen] = useState(false);
  const [note, setNote] = useState("");
  const [url, setUrl] = useState("");
  const [busy, setBusy] = useState(false);
  const current = req === undefined ? data?.request ?? null : req;
  const make = async () => {
    setBusy(true);
    try {
      const r = await askApi.create(note);
      setReq(r.request);
      setUrl(r.url);
      setOpen(false);
    } catch (e) {
      toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't make the link. Try again." });
    } finally {
      setBusy(false);
    }
  };
  const turnOff = async () => {
    setBusy(true);
    try {
      setReq((await askApi.cancel()).request);
      toast.show({ tone: "dark", text: "Link turned off" });
    } catch (e) {
      toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't turn the link off. Try again." });
    } finally {
      setBusy(false);
    }
  };
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(url);
      toast.show({ tone: "dark", text: "Link copied" });
    } catch {
      toast.show({ tone: "dark", text: "Couldn't copy. Select the link and copy it yourself." });
    }
  };
  const live = current?.status === "open";
  return (
    <div className="flex flex-col gap-2 border-t border-slate-100 pt-3" data-testid="ask-parent">
      {url ? (
        <>
          <p className="text-sm font-semibold text-navy">Send this link to your parent or guardian</p>
          <div className="flex flex-wrap items-center gap-2">
            <input readOnly value={url} aria-label="Pay link" className="input h-10 min-w-0 flex-[1_1_240px] font-mono text-xs" onFocus={(e) => e.target.select()} />
            <button type="button" onClick={copy} className="btn btn-secondary btn-sm">Copy link</button>
          </div>
          <p className="text-xs text-slate">It works for 14 days and is shown only now. You can make a new one any time.</p>
        </>
      ) : live ? (
        <p className="text-sm text-slate-600">You asked a parent to pay on {new Date(current!.created).toLocaleDateString("en-US", { month: "short", day: "numeric" })}. The link works until {new Date(current!.expires).toLocaleDateString("en-US", { month: "short", day: "numeric" })}.{" "}
          <button type="button" onClick={() => setOpen(true)} className="cursor-pointer font-semibold text-blue-deep">Make a new link</button>{" · "}
          <button type="button" onClick={turnOff} disabled={busy} aria-busy={busy} className="cursor-pointer font-semibold text-red-700 disabled:opacity-50">Turn it off</button>
        </p>
      ) : !open && (
        <button type="button" onClick={() => setOpen(true)} className="cursor-pointer self-start text-[13px] font-semibold text-blue-deep">Ask a parent to pay</button>
      )}
      {open && (
        <div className="flex flex-col gap-2">
          <label className="flex flex-col gap-1.5 text-[13px] font-semibold">Note for your parent (optional)
            <textarea className="input min-h-[80px] py-2" maxLength={300} value={note} onChange={(e) => setNote(e.target.value)} placeholder="Why you'd like Pro" />
          </label>
          <div className="flex gap-2">
            <button type="button" onClick={make} disabled={busy} aria-busy={busy} className="btn btn-primary btn-sm">Make a link</button>
            <button type="button" onClick={() => setOpen(false)} className="btn btn-secondary btn-sm">Cancel</button>
          </div>
        </div>
      )}
    </div>
  );
}
