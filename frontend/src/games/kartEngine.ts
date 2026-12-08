/** Kart race rules and the road projection, with no React in them. Distances are meters along the track. */
import { clamp } from "./lib";

export const TUNE = {
  length: 1200,
  laps: 2,
  gates: 10,
  gateAt: (i: number) => 110 + i * 110,
  /** A shortcut is offered before these gates (0-based). */
  shortcutsBefore: [3, 7],
  cruise: 14, committed: 22, boosted: 30, muddy: 5,
  boostGate: 1.6, boostShortcut: 2.6, boostItem: 3, mudSeconds: 2,
  shortcutSkip: 22,
  streakForBoost: 3, streakForShield: 5, maxBoosts: 2,
  /** Rivals run at `base` and close part of the gap to the student, so it stays a race without being rigged to a place. */
  rivals: [{ start: 6, base: 11.6, lane: -1, slips: [5] }, { start: 3, base: 10.9, lane: 1, slips: [3, 8] }, { start: -4, base: 10.1, lane: 0, slips: [1, 6, 9] }],
};

export type Lane = 0 | 1 | 2;
/** ask: question up. good: right gate. mud and shield: paused on the fix. fork: choosing a shortcut. */
export type KartPhase = "ask" | "good" | "mud" | "shield" | "fork";
export type KartState = {
  at: number; speed: number; lane: number; rivals: number[]; gate: number; phase: KartPhase; pick: Lane | null;
  boost: number; mud: number; boosts: number; shield: boolean; shortcut: boolean; wasShortcut: boolean; hard: number; streak: number; time: number; over: boolean;
};

export const newKartGame = (): KartState => ({
  at: 0, speed: 0, lane: 0, rivals: TUNE.rivals.map((r) => r.start), gate: 0, phase: "ask", pick: null,
  boost: 0, mud: 0, boosts: 0, shield: false, shortcut: false, wasShortcut: false, hard: 0, streak: 0, time: 0, over: false,
});

/** True while a rival is in the mud after missing one of its gates. */
export const slipping = (i: number, at: number) => TUNE.rivals[i].slips.some((k) => at > TUNE.gateAt(k) + 2 && at < TUNE.gateAt(k) + 26);
export const place = (g: KartState) => 1 + g.rivals.filter((r) => r > g.at).length;

/** Moves time. Returns the lane the student just drove through, or null. Pass that to `resolve`. */
export function step(g: KartState, dt: number): Lane | null {
  if (g.over || g.phase === "mud" || g.phase === "shield") return null;
  const toGate = TUNE.gateAt(g.gate) - g.at;
  const waiting = g.gate < TUNE.gates && (g.phase === "fork" || (g.phase === "ask" && g.pick === null));
  // No answer yet: the kart slows to a crawl before the gate. The clock never answers for the student.
  const target = g.boost > 0 ? TUNE.boosted : g.mud > 0 ? TUNE.muddy : g.phase === "ask" && g.pick !== null ? TUNE.committed : waiting && toGate < 18 ? (toGate < 9 ? 0.4 : 4) : TUNE.cruise;
  g.speed += (target - g.speed) * Math.min(1, dt * 3);
  g.boost = Math.max(0, g.boost - dt);
  g.mud = Math.max(0, g.mud - dt);
  g.at += g.speed * dt;
  if (waiting && g.at > TUNE.gateAt(g.gate) - 2.5) g.at = TUNE.gateAt(g.gate) - 2.5;
  g.lane += ((g.pick === null ? 0 : g.pick - 1) - g.lane) * Math.min(1, dt * 4);
  g.time += dt;
  g.rivals = g.rivals.map((r, i) => r + dt * (slipping(i, r) ? 0.6 : 1) * (TUNE.rivals[i].base + clamp((g.at - r) * 0.2, -3, 14) + Math.sin(g.time * 0.6 + i * 2) * 1.6));
  if (g.at >= TUNE.length || g.rivals.every((r) => r >= TUNE.length)) { g.over = true; return null; }
  return g.phase === "ask" && g.pick !== null && g.gate < TUNE.gates && toGate < 2 ? g.pick : null;
}

export function resolve(g: KartState, ok: boolean) {
  g.wasShortcut = g.shortcut;
  if (ok) {
    g.streak++;
    g.boost = g.shortcut ? TUNE.boostShortcut : TUNE.boostGate;
    if (g.shortcut) g.at += TUNE.shortcutSkip;
    if (g.streak % TUNE.streakForBoost === 0) g.boosts = Math.min(TUNE.maxBoosts, g.boosts + 1);
    if (g.streak % TUNE.streakForShield === 0) g.shield = true;
    g.phase = "good";
  } else if (g.shield) {
    g.shield = false;
    g.phase = "shield";
  } else {
    g.streak = 0;
    g.mud = TUNE.mudSeconds;
    g.speed = 4;
    g.phase = "mud";
  }
}

export function nextGate(g: KartState) {
  if (g.shortcut) g.hard++;
  g.shortcut = false;
  g.gate++;
  g.pick = null;
  g.phase = TUNE.shortcutsBefore.includes(g.gate) ? "fork" : "ask";
}

export function spendBoost(g: KartState) {
  if (!g.boosts || g.over) return;
  g.boosts--;
  g.boost = TUNE.boostItem;
}

// ---- Camera ----
/**
 * Pseudo-3D road. `z` is meters in front of the camera, `o` is sideways in half road widths (-1 left edge, 1 right edge).
 * p(z) is how big something looks at z: 1 at the bumper, 0.5 at 10 meters.
 */
export function camera(g: KartState, phone: boolean) {
  const W = phone ? 400 : 1280;
  const H = phone ? 312 : 440;
  const horizon = H * (phone ? 0.4 : 0.37);
  const half = phone ? 235 : 600;
  const bend = Math.sin(g.at / 95) * (phone ? 120 : 380);
  const p = (z: number) => 10 / (z + 10);
  const Y = (z: number) => horizon + (H - horizon) * p(z);
  const X = (z: number, o: number) => W / 2 + bend * (1 - p(z)) ** 2 + (o * half - (g.lane * half * 2) / 3) * p(z);
  const pt = (z: number, o: number) => `${X(z, o).toFixed(1)} ${Y(z).toFixed(1)}`;
  /** A flat patch of road between z1 and z2, from side a to side b. */
  const quad = (z1: number, z2: number, a: number, b: number) => `M${pt(z1, a)}L${pt(z1, b)}L${pt(z2, b)}L${pt(z2, a)}Z`;
  /** Sprite scale at z. Sprites are drawn for a road 1200 wide. */
  const size = (z: number) => (half / 600) * p(z);
  return { W, H, horizon, bend, X, Y, pt, quad, size };
}
