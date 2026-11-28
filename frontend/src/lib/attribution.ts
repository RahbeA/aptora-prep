export type Attribution = {
  utm_source: string;
  utm_medium: string;
  utm_campaign: string;
  referrer: string;
  referred_by_code: string;
};

let cached: Attribution | null = null;

/** Reads ?utm_*, ?ref and the referrer once, from the landing URL. */
export function getAttribution(): Attribution {
  if (cached) return cached;
  const q = new URLSearchParams(window.location.search);
  const get = (key: string, max = 100) => (q.get(key) ?? "").slice(0, max);
  cached = {
    utm_source: get("utm_source"),
    utm_medium: get("utm_medium"),
    utm_campaign: get("utm_campaign"),
    referrer: document.referrer.slice(0, 300),
    referred_by_code: get("ref", 64),
  };
  return cached;
}
