import { currentUser } from "./auth";

/** Short synthesized sounds for games and practice. Off unless the student turns on Settings > Sound effects. */
let ctx: AudioContext | null = null;

const NOTES = {
  correct: [[660, 0, 0.09], [880, 0.08, 0.12]],
  wrong: [[220, 0, 0.16]],
  win: [[523, 0, 0.1], [659, 0.1, 0.1], [784, 0.2, 0.1], [1047, 0.3, 0.22]],
} as const;

export function playSound(kind: keyof typeof NOTES) {
  if (!currentUser()?.prefs?.sound || typeof window === "undefined") return;
  try {
    ctx ??= new AudioContext();
    const t0 = ctx.currentTime;
    for (const [freq, at, dur] of NOTES[kind]) {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = kind === "wrong" ? "triangle" : "sine";
      osc.frequency.value = freq;
      gain.gain.setValueAtTime(0.0001, t0 + at);
      gain.gain.exponentialRampToValueAtTime(0.12, t0 + at + 0.01);
      gain.gain.exponentialRampToValueAtTime(0.0001, t0 + at + dur);
      osc.connect(gain).connect(ctx.destination);
      osc.start(t0 + at);
      osc.stop(t0 + at + dur + 0.02);
    }
  } catch {
    /* audio unavailable */
  }
}
