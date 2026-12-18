/**
 * Feature flags, read at build time. Each one is off unless its env var is "1".
 * FEATURE_TUTOR: Ask Ace (the AI tutor). Off for launch; the code stays in place.
 */
export const FEATURE_TUTOR = import.meta.env.VITE_FEATURE_TUTOR === "1";
