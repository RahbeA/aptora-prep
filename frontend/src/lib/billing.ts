import { api } from "./api";

export type Billing = {
  pro: boolean;
  source: "founding_100" | "stripe" | null;
  status: string;
  current_period_end: string | null;
  cancel_at_period_end: boolean;
  can_manage: boolean;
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

export const priceLabel = (b: Billing) => `$${(b.price.amount / 100).toFixed(b.price.amount % 100 ? 2 : 0)}/${b.price.interval}`;
