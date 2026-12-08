/** Ace's Obby: one screen-tall level that scrolls sideways. y grows downward, and Ace's y is at his feet. */
export const TUNE = { seconds: 60, run: 225, gravity: 1500, jump: -640, fallY: 470, flagX: 3518, flagBonus: 5, start: [120, 340] as const, worldW: 3700, viewH: 400 };

/** [x, y, width, kind]. 0 grass, 1 blue, 2 gold. Gaps were checked against run and jump, so move them with care. */
export const PLATFORMS: [number, number, number, 0 | 1 | 2][] = [[-200, 340, 620, 0], [520, 340, 260, 0], [840, 280, 150, 1], [1050, 220, 150, 2], [1270, 290, 180, 1], [1530, 340, 380, 0], [1640, 230, 140, 2], [1990, 290, 140, 1], [2200, 230, 140, 2], [2410, 170, 140, 1], [2620, 260, 170, 2], [2870, 340, 330, 0], [2960, 230, 150, 1], [3290, 340, 500, 0]];
export const COINS: [number, number][] = [[300, 300], [350, 300], [600, 300], [660, 300], [880, 240], [940, 240], [1090, 180], [1150, 180], [1330, 250], [1400, 250], [1600, 300], [1680, 190], [1740, 190], [1820, 300], [2030, 250], [2090, 250], [2240, 190], [2300, 190], [2450, 130], [2510, 130], [2680, 220], [2740, 220], [2920, 300], [3000, 190], [3070, 190], [3150, 300], [3340, 300], [3400, 300], [3460, 300]];

export type ObbyState = { x: number; y: number; vy: number; air: boolean; face: -1 | 0 | 1; got: Set<number>; banked: number; left: number; wantJump: number; safe: [number, number]; rest: number; over: boolean };
export const newObby = (): ObbyState => ({ x: TUNE.start[0], y: TUNE.start[1], vy: 0, air: false, face: 0, got: new Set(), banked: 0, left: TUNE.seconds, wantJump: 0, safe: [...TUNE.start], rest: 0, over: false });
export const coins = (g: ObbyState) => g.banked + g.got.size;
/** Jumps pressed just before landing still count for 0.12 seconds. */
export const jump = (g: ObbyState) => { g.wantJump = 0.12; };

export function step(g: ObbyState, dt: number, dir: -1 | 0 | 1) {
  if (g.over) return;
  g.left = Math.max(0, g.left - dt);
  if (g.left === 0) { g.over = true; return; }
  if (g.rest > 0) { g.rest -= dt; return; }
  const feet = g.y;
  g.face = dir;
  g.x = Math.max(20, Math.min(3560, g.x + dir * TUNE.run * dt));
  g.vy += TUNE.gravity * dt;
  g.y += g.vy * dt;
  g.air = true;
  if (g.vy >= 0) for (const [x, y, w] of PLATFORMS) if (g.x > x - 14 && g.x < x + w + 14 && feet <= y + 2 && g.y >= y) {
    g.y = y; g.vy = 0; g.air = false;
    // Well back from the edge, so holding right after a fall doesn't walk straight off again.
    g.safe = [Math.max(x + 70, Math.min(x + w - 70, g.x)), y];
  }
  if (g.wantJump > 0 && !g.air) { g.vy = TUNE.jump; g.air = true; g.wantJump = 0; }
  g.wantJump -= dt;
  // Falling costs nothing but the time it takes. Ace stands still for a moment so you can line up the jump again.
  if (g.y > TUNE.fallY) { [g.x, g.y] = g.safe; g.vy = 0; g.air = false; g.rest = 0.35; }
  COINS.forEach(([x, y], i) => { if (Math.abs(x - g.x) < 30 && Math.abs(y - (g.y - 28)) < 40) g.got.add(i); });
  if (g.x >= TUNE.flagX) { g.banked += g.got.size + TUNE.flagBonus; g.got = new Set(); [g.x, g.y] = TUNE.start; g.vy = 0; g.safe = [...TUNE.start]; }
}
