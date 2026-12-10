/**
 * The only place the site talks to the backend.
 * Endpoint: POST {VITE_API_BASE_URL}/api/waitlist/  ->  200 {"ok": true}
 */
import { getAttribution } from "./attribution";
import { getContentSource, type ContentSource } from "./source";

export type Role = "" | "student" | "parent" | "educator";

export type SignupInput = {
  firstName: string;
  email: string;
  role: Role;
  location: string;
  honeypot: string;
  /** The content they signed up from. Defaults to the last content finished in this tab. */
  source?: ContentSource;
};

export type FieldErrors = { firstName?: string; email?: string };

export class SignupError extends Error {
  fields: FieldErrors;
  constructor(message: string, fields: FieldErrors = {}) {
    super(message);
    this.fields = fields;
  }
}

const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/$/, "");
const NOT_SAVED = "Your signup didn't go through. Your details are still here, so please try again.";

export async function joinWaitlist(input: SignupInput): Promise<void> {
  const source = input.source ?? getContentSource();
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 15000);
  let res: Response;
  try {
    res = await fetch(`${API_BASE}/api/waitlist/`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      signal: controller.signal,
      body: JSON.stringify({
        first_name: input.firstName.trim(),
        email: input.email.trim(),
        role: input.role,
        signup_location: input.location,
        company: input.honeypot,
        source_content: source.content,
        source_score: source.score,
        ...getAttribution(),
      }),
    });
  } catch {
    throw new SignupError(`${NOT_SAVED} Check your connection first.`);
  } finally {
    clearTimeout(timeout);
  }

  const body = await res.json().catch(() => null);
  // Only an explicit {"ok": true} counts. A static host answering 200 with HTML does not.
  if (res.ok && body?.ok === true) return;

  if (res.status === 429)
    throw new SignupError("Too many signups from this network. Please try again a little later.");
  if (res.status === 400 && body?.errors)
    throw new SignupError("Please check the highlighted fields.", {
      firstName: body.errors.first_name?.[0],
      email: body.errors.email?.[0],
    });
  throw new SignupError(body?.detail ?? NOT_SAVED);
}
