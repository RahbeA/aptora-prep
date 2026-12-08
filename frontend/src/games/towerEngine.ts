/** Tower defense rules, with no React in them. `step` moves time, `answer`, `nameTrap` and `build` are the student's moves. */
import type { Trap, TrapQuestion } from "./types";

export type Point = [number, number];
export type TowerMap = { W: number; H: number; path: Point[]; pads: Point[]; scale: number; range: number; base: Point; baseScale: number };

/** Two maps so the board stays readable on a phone. Distances along the path are 0 to 1, so the rules are the same on both. */
export const MAP_WIDE: TowerMap = {
  W: 860, H: 520, scale: 1, range: 230, base: [770, 160], baseScale: 1,
  path: [[-40, 112], [330, 112], [330, 276], [106, 276], [106, 440], [556, 440], [556, 206], [752, 206]],
  pads: [[218, 194], [442, 190], [218, 358], [442, 344], [678, 340]],
};
export const MAP_PHONE: TowerMap = {
  W: 400, H: 344, scale: 0.72, range: 150, base: [352, 238], baseScale: 0.62,
  path: [[-30, 62], [296, 62], [296, 160], [76, 160], [76, 264], [330, 264]],
  pads: [[186, 111], [186, 212], [350, 118], [30, 212], [268, 212]],
};

/** All the tuning in one place. Changing these changes how hard the game is, so play a full game after you do. */
export const TUNE = {
  hearts: 3,
  startEnergy: 40,
  pathSeconds: 85,
  spawnGap: 10,
  /** Enemies step in here, already in view, so the first hit is never off screen. */
  enterAt: 0.04,
  hp: (kind: Trap) => 5 + kind,
  /** A right answer powers every tower for this long. Towers do nothing without it, which is the point of the game. */
  chargeSeconds: 5,
  energyRight: 10,
  energyNamed: 15,
  critDamage: 3,
  waveBonus: 20,
  /** A miss pushes the front enemy this far along the path. */
  missRush: 0.09,
  waves: [[0, 1, 0], [1, 2, 0, 2], [2, 1, 0, 2, 1]] as Trap[][],
};

export type TowerKind = 0 | 1 | 2;
export const TOWERS = [
  { name: "Pencil", does: "Fast, one enemy", cost: 40, sprite: "tower-pencil", every: 0.7, damage: 1 },
  { name: "Compass", does: "Hits everyone nearby", cost: 60, sprite: "tower-compass", every: 1.3, damage: 1 },
  { name: "Eraser", does: "Slows them down", cost: 50, sprite: "tower-eraser", every: 1.1, damage: 0.5 },
] as const;

/** Timers (hurt, slow, rush, left) count down in seconds and only change how the enemy looks or moves. */
export type Enemy = { id: number; kind: Trap; at: number; hp: number; max: number; hurt: number; slow: number; rush: number };
export type Tower = { pad: number; kind: TowerKind; wait: number; aim: number | null; firing: number };
export type Shot = { kind: TowerKind; from: Point; to: Point; left: number };
export type TowerState = {
  enemies: Enemy[]; beaten: (Enemy & { left: number })[]; towers: Tower[]; shots: Shot[]; queue: Trap[]; crit: { at: number; left: number } | null;
  gap: number; energy: number; hearts: number; wave: number; charge: number; named: number; nextId: number; used: [number, number, number];
  note: string; noteLeft: number; over: "won" | "lost" | null; time: number;
};

export const newTowerGame = (): TowerState => ({
  enemies: [], beaten: [], towers: [{ pad: 0, kind: 0, wait: 0, aim: null, firing: 0 }], shots: [], queue: [], crit: null,
  gap: 0, energy: TUNE.startEnergy, hearts: TUNE.hearts, wave: 0, charge: 0, named: 0, nextId: 1, used: [0, 0, 0],
  note: "", noteLeft: 0, over: null, time: 0,
});

/** Point on the path at `at` (0 = start, 1 = base). */
export function pointAt(map: TowerMap, at: number): Point {
  const seg = map.path.slice(1).map((p, i) => Math.hypot(p[0] - map.path[i][0], p[1] - map.path[i][1]));
  let left = Math.max(0, Math.min(1, at)) * seg.reduce((a, b) => a + b, 0);
  let i = 0;
  while (i < seg.length - 1 && left > seg[i]) left -= seg[i++];
  const [a, b, t] = [map.path[i], map.path[i + 1], left / seg[i]];
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
}

export const frontEnemy = (g: TowerState): Enemy | null => g.enemies.reduce<Enemy | null>((a, b) => (!a || b.at > a.at ? b : a), null);

/** The front enemy picks the question, so the student practices the mistake that is about to cost them. */
export function nextQuestion(g: TowerState, bank: TrapQuestion[]): TrapQuestion {
  const kind = frontEnemy(g)?.kind ?? g.queue[0] ?? 0;
  const list = bank.filter((q) => q.trap === kind);
  return list[g.used[kind] % list.length];
}

/** Right: the weak spot opens (call nameTrap next). Wrong: the front enemy runs ahead. */
export function answer(g: TowerState, q: TrapQuestion, ok: boolean) {
  g.used[q.trap]++;
  const front = frontEnemy(g);
  if (!ok && front) { front.at = Math.min(0.98, front.at + TUNE.missRush); front.rush = 2.5; }
}

export function nameTrap(g: TowerState, named: boolean) {
  g.charge += TUNE.chargeSeconds;
  g.energy += named ? TUNE.energyNamed : TUNE.energyRight;
  if (!named) return;
  g.named++;
  const front = frontEnemy(g);
  if (front) { front.hp -= TUNE.critDamage; front.hurt = 0.9; g.crit = { at: front.at, left: 0.9 }; }
}

export const padFree = (g: TowerState, pad: number) => !g.towers.some((t) => t.pad === pad);
export function build(g: TowerState, pad: number, kind: TowerKind) {
  if (!padFree(g, pad) || g.energy < TOWERS[kind].cost) return false;
  g.energy -= TOWERS[kind].cost;
  g.towers.push({ pad, kind, wait: 0, aim: null, firing: 0 });
  return true;
}

function fire(g: TowerState, map: TowerMap, dt: number) {
  for (const t of g.towers) {
    t.wait -= dt;
    const [x, y] = map.pads[t.pad];
    const near = g.enemies.map((e) => ({ e, p: pointAt(map, e.at) })).filter(({ p }) => Math.hypot(p[0] - x, p[1] - y) < map.range).sort((a, b) => b.e.at - a.e.at);
    if (!near.length) continue;
    const { e, p } = near[0];
    t.aim = (Math.atan2(p[1] - y, p[0] - x) * 180) / Math.PI;
    if (t.wait > 0) continue;
    const kind = TOWERS[t.kind];
    t.wait = kind.every;
    t.firing = 0.2;
    for (const hit of t.kind === 1 ? near.map((n) => n.e) : [e]) { hit.hp -= kind.damage; hit.hurt = 0.22; if (t.kind === 2) hit.slow = 2.2; }
    g.shots.push({ kind: t.kind, from: [x, y], to: p, left: t.kind === 1 ? 0.35 : t.kind === 2 ? 0.3 : 0.18 });
  }
}

/** `paused` while the student is naming a trap, reading a miss or placing a tower. Effects still finish playing. */
export function step(g: TowerState, map: TowerMap, dt: number, paused: boolean) {
  if (g.over) return;
  g.shots = g.shots.filter((s) => (s.left -= dt) > 0);
  g.beaten = g.beaten.filter((b) => (b.left -= dt) > 0);
  if (g.crit && (g.crit.left -= dt) <= 0) g.crit = null;
  if (g.noteLeft > 0 && (g.noteLeft -= dt) <= 0) g.note = "";
  for (const t of g.towers) t.firing = Math.max(0, t.firing - dt);
  for (const e of g.enemies) e.hurt = Math.max(0, e.hurt - dt);
  if (paused) return;
  g.time += dt;
  g.gap -= dt;
  if (g.queue.length && g.gap <= 0) {
    const kind = g.queue.shift()!;
    g.enemies.push({ id: g.nextId++, kind, at: TUNE.enterAt, hp: TUNE.hp(kind), max: TUNE.hp(kind), hurt: 0, slow: 0, rush: 0 });
    g.gap = TUNE.spawnGap;
  }
  for (const e of g.enemies) {
    e.at += (dt / TUNE.pathSeconds) * (e.slow > 0 ? 0.45 : 1);
    e.slow = Math.max(0, e.slow - dt);
    e.rush = Math.max(0, e.rush - dt);
  }
  if (g.charge > 0) { g.charge -= dt; fire(g, map, dt); }
  g.enemies = g.enemies.filter((e) => {
    if (e.hp <= 0) { g.beaten.push({ ...e, left: 0.9 }); return false; }
    if (e.at < 1) return true;
    g.hearts--;
    g.note = `${["Flip", "Halfsy", "Wobble"][e.kind]} reached the base`;
    g.noteLeft = 2.5;
    return false;
  });
  if (g.hearts <= 0) { g.over = "lost"; return; }
  if (!g.enemies.length && !g.queue.length) {
    if (g.wave >= TUNE.waves.length) { g.over = "won"; return; }
    g.queue = [...TUNE.waves[g.wave++]];
    g.gap = 1.2;
    if (g.wave > 1) g.energy += TUNE.waveBonus;
    g.note = `Wave ${g.wave} of ${TUNE.waves.length}${g.wave > 1 ? ` · +${TUNE.waveBonus} energy` : ""}`;
    g.noteLeft = 2.5;
  }
}
