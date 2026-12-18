/**
 * Remembers which piece of content (a diagnostic, a simulator) the visitor finished last,
 * so any waitlist form they use afterwards in this tab records where they came from.
 * Stored in sessionStorage: never sent anywhere except with a signup.
 */
export type ContentSource = { content: string; score: string };

const KEY = "aptora_content_source";
const EMPTY: ContentSource = { content: "", score: "" };

export function recordContentSource(content: string, score = "") {
  try {
    sessionStorage.setItem(KEY, JSON.stringify({ content, score }));
  } catch {
    /* storage blocked: the results-page form still passes its source directly */
  }
}

export function getContentSource(): ContentSource {
  try {
    const raw = JSON.parse(sessionStorage.getItem(KEY) ?? "null");
    if (raw && typeof raw.content === "string") return { content: raw.content.slice(0, 40), score: String(raw.score ?? "").slice(0, 20) };
  } catch {
    /* ignore */
  }
  return EMPTY;
}
