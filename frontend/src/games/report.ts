/** Sends per-skill game results to the knowledge model. Kept apart from skills.ts so that one stays unit-testable. */
import { api } from "../lib/api";
import { MAX_RESULTS, type SkillResult } from "./skills";

/**
 * Send a finished round's results. Fire and forget: a failure (offline, throttled, endpoint not deployed yet)
 * never reaches the game. One round_id per round, so a retry or a double finish is a no-op on the server.
 */
export function reportSkills(game: string, results: SkillResult[], roundId: string = crypto.randomUUID()) {
  if (!results.length) return;
  void api("knowledge/events/", { game, round_id: roundId, results: results.slice(0, MAX_RESULTS) }).catch(() => {});
}
