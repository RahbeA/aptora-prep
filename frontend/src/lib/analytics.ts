/**
 * Product analytics. Events go to our own backend (POST /api/events/), never to a third party.
 *
 * Only the names in CLIENT_EVENTS are sent; the backend rejects anything else (server-only events
 * such as test_complete are recorded by Django with `analytics.track()`). The older names below are
 * still accepted by track() so existing callers keep working; they reach the optional provider only.
 * A `page_view` on a marketing page is also sent as `landing_view`.
 *
 * Never pass names, emails or other personal data in props (the server drops keys like `email`).
 */
export type ClientEvent = "landing_view" | "onboarding_step";

export type AnalyticsEvent =
  | ClientEvent
  | "page_view"
  | "waitlist_cta_click"
  | "waitlist_form_start"
  | "waitlist_signup_success"
  | "diagnostic_start"
  | "diagnostic_complete"
  | "actillion_waitlist_modal";

type Props = Record<string, string | number | boolean>;
type Provider = (event: AnalyticsEvent, props: Props) => void;
type Sender = (name: ClientEvent, props: Props) => void;

/** Must match backend/analytics/events.py CLIENT_EVENTS. */
export const CLIENT_EVENTS: readonly ClientEvent[] = ["landing_view", "onboarding_step"];

/** Signed-in and account areas: a page_view there is not a landing view. */
const APP_PREFIXES = ["/app", "/parent", "/ops", "/dev", "/login", "/signup", "/forgot-password", "/reset-password", "/verify-email", "/pay"];

export const isLandingPath = (path: string) => !APP_PREFIXES.some((p) => path === p || path.startsWith(`${p}/`));

const csrfToken = () => (typeof document === "undefined" ? "" : (document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/)?.[1] ?? ""));

/** Fire-and-forget POST. Analytics must never break or slow down the page. */
const postEvent: Sender = (name, props) => {
  if (typeof window === "undefined" || typeof fetch === "undefined") return;
  const env = (import.meta as { env?: Record<string, string | undefined> }).env;
  const base = (env?.VITE_API_BASE_URL ?? "").replace(/\/$/, "");
  const token = csrfToken();
  fetch(`${base}/api/events/`, {
    method: "POST",
    credentials: "include",
    keepalive: true,
    headers: { "Content-Type": "application/json", Accept: "application/json", ...(token ? { "X-CSRFToken": token } : {}) },
    body: JSON.stringify({ name, props }),
  }).catch(() => {});
};

let sender: Sender = postEvent;
/** Tests only: replace the network sender. */
export const setSender = (next: Sender) => {
  sender = next;
};

let provider: Provider = () => {};
/** Optional extra sink (e.g. console logging in dev). The backend sender always runs. */
export const setAnalyticsProvider = (next: Provider) => {
  provider = next;
};

export const track = (event: AnalyticsEvent, props: Props = {}, path = typeof window === "undefined" ? "" : window.location.pathname) => {
  try {
    provider(event, props);
  } catch {
    /* a broken provider must not break the page */
  }
  try {
    if ((CLIENT_EVENTS as readonly string[]).includes(event)) sender(event as ClientEvent, props);
    else if (event === "page_view" && path && isLandingPath(path)) sender("landing_view", { ...props, path: path.slice(0, 200) });
  } catch {
    /* analytics must never break the page */
  }
};
