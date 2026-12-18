/**
 * JSON calls to the Django API (same origin; Vite proxies /api in dev).
 * Sends the session cookie and Django's CSRF token on every unsafe request.
 */
const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/$/, "");

export type FieldErrors = Record<string, string>;

export class ApiError extends Error {
  status: number;
  fields: FieldErrors;
  constructor(message: string, status: number, fields: FieldErrors = {}) {
    super(message);
    this.status = status;
    this.fields = fields;
  }
}

const csrfToken = () => document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/)?.[1] ?? "";

/** Make sure the csrftoken cookie exists (GET /api/auth/me/ sets it). */
async function ensureCsrf() {
  if (!csrfToken()) await fetch(`${API_BASE}/api/auth/me/`, { credentials: "include" });
}

const GENERIC = "Something went wrong. Please try again.";

/** `signal` aborts the request (it then rejects with an ApiError of status 0, like a lost connection). */
export async function api<T>(path: string, body?: unknown, method?: "GET" | "POST" | "PUT", signal?: AbortSignal): Promise<T> {
  const verb = method ?? (body === undefined ? "GET" : "POST");
  if (verb !== "GET") await ensureCsrf();
  let res: Response;
  try {
    res = await fetch(`${API_BASE}/api/${path}`, {
      method: verb,
      credentials: "include",
      headers: {
        Accept: "application/json",
        ...(verb !== "GET" ? { "Content-Type": "application/json", "X-CSRFToken": csrfToken() } : {}),
      },
      body: verb !== "GET" ? JSON.stringify(body ?? {}) : undefined,
      signal,
    });
  } catch {
    throw new ApiError("We couldn't reach Aptora. Check your connection and try again.", 0);
  }
  const data = await res.json().catch(() => null);
  if (res.ok) return data as T;

  if (res.status === 429) throw new ApiError("Too many attempts. Please wait a few minutes and try again.", 429);
  // DRF errors: {"detail": "..."} or {"field": ["..."], "non_field_errors": [...]}.
  const fields: FieldErrors = {};
  let message = typeof data?.detail === "string" ? data.detail : "";
  if (data && typeof data === "object") {
    for (const [key, value] of Object.entries(data)) {
      if (key === "detail") continue;
      const first = Array.isArray(value) ? String(value[0]) : typeof value === "string" ? value : "";
      if (!first) continue;
      if (key === "non_field_errors") message ||= first;
      else fields[key] = first;
    }
  }
  if (res.status === 403 && !message) message = "Your session expired. Refresh the page and try again.";
  throw new ApiError(message || (Object.keys(fields).length ? "Please check the highlighted fields." : GENERIC), res.status, fields);
}
