/** Constants and pure helpers ported from the design's component script (Actillion.dc.html). */

export const KM = 0.15; // km per point: every point lifts Ace 150 m
export const ROUND_SECONDS = 25;

export type TierKey = "common" | "over" | "sharp" | "rare" | "curve" | "ace";
export type Tier = { k: TierKey; n: string; p: number; c: string; i: IconName; e: string; line: string };

export type IconName =
  | "cloud" | "brain" | "zap" | "plane" | "rocket" | "crown" | "calculator" | "pen-line" | "flask-conical"
  | "x" | "trophy" | "flame" | "flame-kindling" | "minus" | "timer-off" | "copy" | "arrow-left" | "check"
  | "share-2" | "user-plus" | "message-circle" | "camera" | "mail" | "circle-dot" | "satellite";

export const TIERS: Tier[] = [
  { k: "common", n: "Common", p: 10, c: "#a9b6d3", i: "cloud", e: "☁️", line: "Half the room said it too." },
  { k: "over", n: "Overthought", p: 15, c: "#c4b5fd", i: "brain", e: "\u{1f9e0}", line: "Felt clever. So did the rest of the class." },
  { k: "sharp", n: "Sharp", p: 30, c: "#5aa9ff", i: "zap", e: "⚡", line: "Solid. Right there with the pack." },
  { k: "rare", n: "Rare", p: 60, c: "#5eead4", i: "plane", e: "✈️", line: "Not many people got there. Nice pull." },
  { k: "curve", n: "Curve Breaker", p: 85, c: "#ff8cc0", i: "rocket", e: "\u{1f680}", line: "That one wrecks the curve." },
  { k: "ace", n: "Ace Level", p: 100, c: "#ffc53d", i: "crown", e: "\u{1f451}", line: "Ace has barely seen that answer. Unreal." },
];
export const tk = (k: string | null | undefined) => TIERS.find((t) => t.k === k);

export const SEC: Record<string, IconName> = { Math: "calculator", English: "pen-line", Science: "flask-conical" };

export const FACTS: [number, string][] = [
  [0.4, "most clouds float down here"], [5.5, "half the air is now below you"], [8.8, "Everest’s peak, 8,849 m"],
  [11, "jets cruise around here"], [12, "THE STRATOSPHERE"], [18, "the Concorde cruised up here"],
  [21, "U-2 spy planes fly here"], [25, "the ozone layer is thickest here"], [33, "weather balloons pop by here"],
  [39, "Felix Baumgartner jumped from 39 km"], [41.4, "highest skydive ever, 41.4 km"], [50, "THE MESOSPHERE"],
  [60, "the sky is almost black"], [80, "most meteors burn up here"], [85, "THE THERMOSPHERE"],
  [100, "THE KÁRMÁN LINE: space starts here"], [105, "a perfect run ends here"],
];

const SKY: [number, number[]][] = [
  [0, [220, 239, 255]], [3, [168, 211, 255]], [8, [111, 176, 255]], [12, [61, 139, 245]], [20, [37, 99, 235]],
  [32, [27, 63, 158]], [45, [22, 40, 94]], [60, [16, 28, 56]], [80, [11, 20, 48]], [100, [7, 13, 31]],
];

export const BANDS: [number, number, string, string][] = [
  [0, 80, "Troposphere", "Still under the jets. Plenty of sky left."],
  [81, 330, "Stratosphere", "Above the weather. Solid run."],
  [331, 566, "Mesosphere", "Meteors burn up around here. Seriously high."],
  [567, 666, "Thermosphere", "The sky is black. Almost there."],
  [667, 700, "Space", "Past the Kármán line. An Ace Level run."],
];
export const bandFor = (score: number) => BANDS.find((b) => score >= b[0] && score <= b[1]) || BANDS[0];

export const RULES = [
  "7 prompts a day. Same 7 for everyone.",
  "25 seconds to name one right answer.",
  "Rare answers fly high. Obvious ones barely leave the ground.",
  "The pick that feels clever? Half the class thought of it too.",
  "Every point lifts Ace 150 metres. 700 reaches space.",
  "One run a day. No second tries.",
];

export function sky(a: number) {
  let i = 0;
  while (i < SKY.length - 2 && a > SKY[i + 1][0]) i++;
  const [a0, c0] = SKY[i];
  const [a1, c1] = SKY[i + 1];
  const f = Math.max(0, Math.min(1, (a - a0) / (a1 - a0)));
  return "rgb(" + c0.map((c, j) => Math.round(c + (c1[j] - c) * f)).join(",") + ")";
}

/** Where Ace sits on screen (fraction from the top) at altitude a. */
export function anc(a: number) {
  const t = Math.max(0, Math.min(1, a / 6));
  return 0.97 - 0.37 * t * t * (3 - 2 * t);
}

export function rnd(k: number, n: number) {
  const x = Math.sin(k * 127.1 + n * 311.7) * 43758.5453;
  return x - Math.floor(x);
}

export const km = (a: number) => a.toFixed(1) + " km";
export const easeInOutCubic = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

/** Keep math in messages from breaking across lines, like the design's nb(). */
export const nb = (s: string) => s.replace(/ ([=+−→]) /g, " $1 ");

export const hx = (c: string, a: number) => c + Math.round(a * 255).toString(16).padStart(2, "0");

export function shareLabel(share: number) {
  if (share < 1) return "under 1%";
  return (share < 10 ? Math.round(share * 10) / 10 : Math.round(share)) + "%";
}

export function countdown(to: number) {
  const s = Math.max(0, Math.floor(to / 1000));
  const p = (n: number) => String(n).padStart(2, "0");
  return `${p(Math.floor(s / 3600))}:${p(Math.floor((s % 3600) / 60))}:${p(s % 60)}`;
}
