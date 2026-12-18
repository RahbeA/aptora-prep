/**
 * First-touch attribution. On a visitor's first visit we note where they came from in a first-party
 * cookie that lasts 30 days. A later visit with new UTMs does not overwrite it while it lives.
 *
 * The waitlist form sends these values in its body; account signup (password or Google) sends the
 * cookie itself, which the server reads. The server cleans and caps everything again (accounts/attribution.py).
 * No PII: the referrer and landing page keep their path only, never a query string.
 */
export type Attribution = {
  utm_source: string;
  utm_medium: string;
  utm_campaign: string;
  utm_content: string;
  utm_term: string;
  ref: string;
  series: string;
  ep: string;
  landing_path: string;
  referrer: string;
};

export const COOKIE = "aptora_ft";
const MAX_AGE = 60 * 60 * 24 * 30;
const MAX_COOKIE = 3000;

const QUERY: [keyof Attribution, number][] = [
  ["utm_source", 100],
  ["utm_medium", 100],
  ["utm_campaign", 100],
  ["utm_content", 100],
  ["utm_term", 100],
  ["ref", 64],
  ["series", 64],
  ["ep", 16],
];
const FIELDS: (keyof Attribution)[] = [...QUERY.map(([k]) => k), "landing_path", "referrer"];
const EMAIL = /[^\s@/]+@[^\s@/]+\.[a-z]{2,}/i;

const clip = (v: string, max: number) => {
  const s = v.replace(/[\x00-\x1f\x7f]/g, "").trim();
  return EMAIL.test(s) ? "" : s.slice(0, max);
};

/** Origin and path only: a referrer's query string can carry search terms or tokens. */
export function cleanReferrer(raw: string): string {
  try {
    const u = new URL(raw);
    if (u.protocol !== "http:" && u.protocol !== "https:") return "";
    return clip(u.origin + u.pathname, 300);
  } catch {
    return "";
  }
}

/** The values for a first visit to `search` / `pathname`, arriving from `referrer`. */
export function fromLanding(search: string, pathname: string, referrer: string): Attribution {
  const q = new URLSearchParams(search);
  const out = Object.fromEntries(QUERY.map(([k, max]) => [k, clip(q.get(k) ?? "", max)])) as Attribution;
  out.landing_path = clip(pathname.startsWith("/") && !pathname.startsWith("//") ? pathname : "/", 200);
  out.referrer = cleanReferrer(referrer);
  return out;
}

/** Parse a stored cookie value. Anything malformed counts as no cookie. */
export function parseCookie(raw: string): Attribution | null {
  try {
    const data = JSON.parse(decodeURIComponent(raw));
    if (!data || typeof data !== "object" || Array.isArray(data)) return null;
    return Object.fromEntries(FIELDS.map((k) => [k, typeof data[k] === "string" ? data[k] : ""])) as Attribution;
  } catch {
    return null;
  }
}

/** The cookie value to store. Shortens values if the encoded cookie would be too big. */
export function encodeCookie(a: Attribution): string {
  const value = encodeURIComponent(JSON.stringify(a));
  if (value.length <= MAX_COOKIE) return value;
  return encodeURIComponent(JSON.stringify(Object.fromEntries(FIELDS.map((k) => [k, a[k].slice(0, 40)]))));
}

function readCookie(): Attribution | null {
  const m = document.cookie.match(new RegExp(`(?:^|;\\s*)${COOKIE}=([^;]*)`));
  return m ? parseCookie(m[1]) : null;
}

function writeCookie(a: Attribution) {
  const secure = window.location.protocol === "https:" ? "; Secure" : "";
  document.cookie = `${COOKIE}=${encodeCookie(a)}; Max-Age=${MAX_AGE}; Path=/; SameSite=Lax${secure}`;
}

let cached: Attribution | null = null;

/** The visitor's first touch. main.tsx calls this at load, which records it on the first visit. */
export function getAttribution(): Attribution {
  if (cached) return cached;
  const stored = readCookie();
  if (stored) {
    cached = stored;
  } else {
    cached = fromLanding(window.location.search, window.location.pathname, document.referrer);
    try {
      writeCookie(cached);
    } catch {
      /* cookies blocked: this page load still sends what it saw */
    }
  }
  return cached;
}
