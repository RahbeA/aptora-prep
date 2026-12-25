/** The one button under a mini check. After a miss the right answer is already marked and explained, so the
 *  student taps "Got it" and moves on. Only kinds whose reveal can't mark the answer (typed ones, `keyed`
 *  false) keep Try again. */
export type MiniAction = "check" | "got_it" | "retry" | "none";

export function miniAction(result: { correct: boolean } | null, keyed: boolean, acknowledged: boolean): MiniAction {
  if (!result) return "check";
  if (result.correct || acknowledged) return "none";
  return keyed ? "got_it" : "retry";
}
