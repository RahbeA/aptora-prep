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
  price: { amount: number; currency: string; interval: string };
};

export const billingApi = {
  status: () => api<Billing>("billing/"),
  /** Pro is never granted here: Stripe's verified webhook grants it after payment. */
  checkout: () => api<{ url: string }>("billing/checkout/", {}),
  portal: () => api<{ url: string }>("billing/portal/", {}),
};

export const priceLabel = (b: { price: Billing["price"] }) => `$${(b.price.amount / 100).toFixed(b.price.amount % 100 ? 2 : 0)}/${b.price.interval}`;

// ---- B2: ask a parent to pay ----
export type AskRequest = { status: "open" | "paid" | "cancelled" | "expired"; note: string; created: string; expires: string };
export type PayPreview = {
  student: string; note: string; status: AskRequest["status"]; student_has_pro: boolean; paid_by_you: boolean;
  can_pay: boolean; is_parent: boolean; available: boolean; price: Billing["price"];
};
export type PayingFor = { name: string; active: boolean; status: string; current_period_end: string | null; cancel_at_period_end: boolean };

export const askApi = {
  get: () => api<{ request: AskRequest | null }>("billing/ask/"),
  /** The link is shown only here: the server stores just a hash of it. */
  create: (note: string) => api<{ request: AskRequest; url: string }>("billing/ask/", { note }),
  cancel: () => api<{ request: AskRequest | null }>("billing/ask/", { cancel: true }),
  preview: (token: string) => api<PayPreview>(`billing/pay/${encodeURIComponent(token)}/`),
  checkout: (token: string) => api<{ url: string }>(`billing/pay/${encodeURIComponent(token)}/checkout/`, {}),
};

/** A parent who opens a pay link signed out comes back to it after signing up and verifying. */
const PAY_NEXT = "aptora_pay_next";
export function rememberPayLink(path: string) {
  try {
    sessionStorage.setItem(PAY_NEXT, path);
  } catch {
    /* storage blocked: they can open the link again */
  }
}
export function payLink(): string | null {
  try {
    const p = sessionStorage.getItem(PAY_NEXT);
    return p && p.startsWith("/pay/") ? p : null;
  } catch {
    return null;
  }
}
export function forgetPayLink() {
  try {
    sessionStorage.removeItem(PAY_NEXT);
  } catch {
    /* nothing to do */
  }
}
