import { api } from "./api";

export type Billing = {
  pro: boolean;
  source: "founding_100" | "stripe" | null;
  status: string;
  current_period_end: string | null;
  cancel_at_period_end: boolean;
  can_manage: boolean;
  /** B2: first name of the parent paying for this student's Pro. */
  paid_by: string | null;
  /** Parent accounts: the students whose Pro they pay for. */
  paying_for?: PayingFor[];
  /** Stripe is configured (test mode, or live once Rahbe allows it). */
  available: boolean;
  /** The configured Pro price: what a new subscriber would pay. */
  price: Price;
  /** What this subscriber pays, while on a paid plan. Null if Stripe didn't send it. */
  subscribed_price: Price | null;
};

export type Price = { amount: number; currency: string; interval: string };

export const billingApi = {
  status: () => api<Billing>("billing/"),
  /** Pro is never granted here: Stripe's verified webhook grants it after payment. */
  checkout: () => api<{ url: string }>("billing/checkout/", {}),
  portal: () => api<{ url: string }>("billing/portal/", {}),
};

export const priceLabel = (p: Price) => `$${(p.amount / 100).toFixed(p.amount % 100 ? 2 : 0)}/${p.interval}`;

// ---- B2: ask a parent to pay ----
export type AskRequest = { status: "open" | "paid" | "cancelled" | "expired"; note: string; created: string; expires: string };
/** Parents and the student who made the link get the name and note; anyone else only the status. */
export type PayPreview = {
  status: AskRequest["status"]; is_parent: boolean; available: boolean; price: Billing["price"];
  student?: string; note?: string; student_has_pro?: boolean; paid_by_you?: boolean; can_pay?: boolean;
};
/** `price` is what that subscription pays (null if Stripe didn't send it), never today's configured price. */
export type PayingFor = { name: string; active: boolean; status: string; current_period_end: string | null; cancel_at_period_end: boolean; price: Price | null };

export const askApi = {
  get: () => api<{ request: AskRequest | null }>("billing/ask/"),
  /** The link is shown only here: the server stores just a hash of it. */
  create: (note: string) => api<{ request: AskRequest; url: string }>("billing/ask/", { note }),
  cancel: () => api<{ request: AskRequest | null }>("billing/ask/", { cancel: true }),
  /** The token goes in the request body, never in a URL. */
  preview: (token: string) => api<PayPreview>("billing/pay/preview/", { token }),
  checkout: (token: string) => api<{ url: string }>("billing/pay/checkout/", { token }),
};

/**
 * The pay link is /pay#t=<token>. The token stays in the URL fragment, which browsers never send to a server,
 * in a Referer header or to analytics. On arrival it moves into this tab's sessionStorage and the fragment is
 * cleared, so it survives sign-in, sign-up, email verification and the round trip to Stripe Checkout.
 */
const PAY_TOKEN = "aptora_pay_token";
/** In-memory copy for when storage is blocked: a second call (e.g. React StrictMode running the initializer twice)
 * finds the fragment already cleared and falls back to this. It lasts until the page reloads. */
let memoryToken: string | null = null;
/** Moves a token in the fragment into sessionStorage and returns it (or null if the URL has none), so the
 * page can use it this time even when storage is blocked. */
export function stashPayToken(): string | null {
  const m = window.location.hash.match(/^#t=([A-Za-z0-9_-]{20,64})$/);
  if (!m) return null;
  memoryToken = m[1];
  try {
    sessionStorage.setItem(PAY_TOKEN, m[1]);
  } catch {
    /* storage blocked: the caller still gets the token from the return value this time */
  }
  window.history.replaceState(window.history.state, "", window.location.pathname + window.location.search);
  return m[1];
}
export function payToken(): string | null {
  try {
    return sessionStorage.getItem(PAY_TOKEN) ?? memoryToken;
  } catch {
    return memoryToken;
  }
}
/** Where a parent who came from a pay link goes after signing up and verifying. */
export const payLink = (): string | null => (payToken() ? "/pay" : null);
export function forgetPayToken() {
  memoryToken = null;
  try {
    sessionStorage.removeItem(PAY_TOKEN);
  } catch {
    /* nothing to do */
  }
}
