import type { Results } from "./api";
import { BANDS, FACTS, km, KM, tk } from "./data";

/**
 * The image people send to friends: a 1080×1350 (4:5) card that reads well in a chat or a story.
 * Ace is the official artwork (/ace-mascot.svg), drawn as an image, never redrawn.
 */
export const CARD_W = 1080;
export const CARD_H = 1350;

const DISPLAY = "'Gabarito Variable', Gabarito, sans-serif";
const MONO = "'JetBrains Mono Variable', 'JetBrains Mono', ui-monospace, monospace";

function loadImage(src: string): Promise<HTMLImageElement | null> {
  return new Promise((res) => {
    const img = new Image();
    img.onload = () => res(img);
    img.onerror = () => res(null);
    img.src = src;
  });
}

function rr(g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
  g.beginPath();
  g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r);
  g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r);
  g.arcTo(x, y, x + w, y, r);
  g.closePath();
}

function spaced(g: CanvasRenderingContext2D, text: string, x: number, y: number, spacing: number, align: "left" | "center" = "left") {
  const chars = [...text];
  const w = chars.reduce((s, ch) => s + g.measureText(ch).width + spacing, -spacing);
  let cx = align === "center" ? x - w / 2 : x;
  g.textAlign = "left";
  for (const ch of chars) {
    g.fillText(ch, cx, y);
    cx += g.measureText(ch).width + spacing;
  }
  return w;
}

export async function drawCard(r: Results): Promise<Blob> {
  await Promise.all([
    document.fonts?.load(`900 100px ${DISPLAY}`),
    document.fonts?.load(`800 40px ${MONO}`),
    document.fonts?.load(`500 30px ${MONO}`),
  ].map((p) => p?.catch(() => null)));
  const ace = await loadImage("/ace-mascot.svg");

  const W = CARD_W, H = CARD_H;
  const c = document.createElement("canvas");
  c.width = W;
  c.height = H;
  const g = c.getContext("2d")!;
  g.textBaseline = "alphabetic";

  // Sky: space at the top, bright air at the bottom.
  const sky = g.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(0, "#03060f");
  sky.addColorStop(0.35, "#0a1636");
  sky.addColorStop(0.68, "#17327a");
  sky.addColorStop(0.9, "#2f6fe0");
  sky.addColorStop(1, "#6fb6ff");
  g.fillStyle = sky;
  g.fillRect(0, 0, W, H);

  // Stars, fading out as the air gets thicker.
  for (let i = 0; i < 140; i++) {
    const x = (Math.sin(i * 91.7) * 0.5 + 0.5) * W;
    const y = Math.pow(Math.sin(i * 47.3) * 0.5 + 0.5, 1.6) * H * 0.7;
    g.globalAlpha = Math.max(0, 0.9 - y / (H * 0.7)) * (0.45 + (i % 5) / 9);
    g.fillStyle = "#fff";
    const s = i % 7 === 0 ? 4 : i % 3 === 0 ? 3 : 2;
    g.fillRect(x, y, s, s);
  }
  g.globalAlpha = 1;

  // Earth's curve glowing at the bottom.
  const glow = g.createRadialGradient(W / 2, H + 1500, 1500, W / 2, H + 1500, 1720);
  glow.addColorStop(0, "rgba(190,230,255,0.85)");
  glow.addColorStop(0.2, "rgba(124,196,255,0.35)");
  glow.addColorStop(1, "rgba(124,196,255,0)");
  g.fillStyle = glow;
  g.fillRect(0, H - 320, W, 320);

  // ---- The climb column on the left: ruler, trail and Ace at the height reached.
  const colX = 150, top = 250, bottom = 1150;
  const yOf = (score: number) => bottom - (Math.min(700, Math.max(0, score)) / 700) * (bottom - top);
  g.strokeStyle = "rgba(207,224,255,0.28)";
  g.lineWidth = 2;
  g.beginPath();
  g.moveTo(70, top);
  g.lineTo(70, bottom);
  g.stroke();
  // Band boundaries as ticks; the Kármán line (where space starts) is labeled.
  for (const [from] of BANDS.slice(1)) {
    const y = yOf(from);
    g.strokeStyle = "rgba(207,224,255,0.45)";
    g.beginPath();
    g.moveTo(60, y);
    g.lineTo(80, y);
    g.stroke();
  }
  g.font = `700 16px ${MONO}`;
  g.fillStyle = "rgba(207,224,255,0.75)";
  g.textAlign = "left";
  g.fillText("SPACE", 50, yOf(667) - 12);
  g.fillText("0 KM", 50, bottom + 30);
  const yMe = yOf(r.score);
  const trail = g.createLinearGradient(0, bottom, 0, yMe);
  trail.addColorStop(0, "rgba(255,197,61,0)");
  trail.addColorStop(0.5, "rgba(255,197,61,0.55)");
  trail.addColorStop(1, "rgba(255,240,200,0.95)");
  g.fillStyle = trail;
  rr(g, colX - 9, yMe + 40, 18, Math.max(0, bottom - yMe - 40), 9);
  g.fill();
  const halo = g.createRadialGradient(colX, yMe, 10, colX, yMe, 150);
  halo.addColorStop(0, "rgba(255,214,120,0.55)");
  halo.addColorStop(1, "rgba(255,214,120,0)");
  g.fillStyle = halo;
  g.fillRect(colX - 150, yMe - 150, 300, 300);
  if (ace) g.drawImage(ace, colX - 90, yMe - 110, 180, 180);
  // Altitude tag under Ace, on its own dark pill so the trail doesn't run through it.
  g.font = `800 22px ${MONO}`;
  const tag = `+${km(r.score * KM)}`;
  const tw = g.measureText(tag).width + 24;
  const ty = Math.min(bottom - 10, yMe + 96);
  g.fillStyle = "rgba(5,10,26,0.85)";
  rr(g, colX - tw / 2, ty - 26, tw, 36, 18);
  g.fill();
  g.strokeStyle = "rgba(255,197,61,0.8)";
  g.lineWidth = 2;
  g.stroke();
  g.fillStyle = "#ffc53d";
  g.textAlign = "center";
  g.fillText(tag, colX, ty);

  // ---- Right column: the result.
  const x = 300, right = W - 70;

  g.font = `900 64px ${DISPLAY}`;
  g.textAlign = "left";
  g.fillStyle = "#7cc4ff";
  g.fillText("ACT", x, 150);
  const wAct = g.measureText("ACT").width;
  g.fillStyle = "#fff";
  g.fillText("ILLION", x + wAct, 150);
  const wAll = g.measureText("ACTILLION").width;
  g.font = `800 30px ${MONO}`;
  const num = `#${r.number}`;
  const nW = g.measureText(num).width + 28;
  g.fillStyle = "#ffc53d";
  rr(g, x + wAll + 18, 108, nW, 50, 8);
  g.fill();
  g.fillStyle = "#101c38";
  g.fillText(num, x + wAll + 32, 144);

  g.font = `700 22px ${MONO}`;
  g.fillStyle = "rgba(207,224,255,0.75)";
  const who = r.player?.name ? `${r.player.name.toUpperCase()}'S DAILY CLIMB` : "TODAY'S DAILY CLIMB";
  spaced(g, who, x, 200, 3);

  g.font = `900 250px ${DISPLAY}`;
  g.fillStyle = "#fff";
  g.shadowColor = "rgba(124,196,255,0.6)";
  g.shadowBlur = 40;
  g.fillText(String(r.score), x - 8, 440);
  const sW = g.measureText(String(r.score)).width;
  g.shadowBlur = 0;
  g.font = `800 56px ${DISPLAY}`;
  g.fillStyle = "rgba(207,224,255,0.7)";
  g.fillText("/700", x + sW + 4, 440);

  g.font = `800 34px ${MONO}`;
  g.fillStyle = "#ffc53d";
  spaced(g, `${r.band.name.toUpperCase()}`, x, 510, 6);
  g.font = `500 30px ${DISPLAY}`;
  g.fillStyle = "#e6efff";
  g.fillText(r.band.line, x, 560, right - x);

  if (r.players > 1) {
    const pct = Math.round(r.percentile);
    g.font = `800 26px ${MONO}`;
    g.fillStyle = "#5eead4";
    spaced(g, `HIGHER THAN ${pct}% OF CLIMBERS`, x, 620, 2);
  }

  // Seven rounds as tiles: color is the rarity tier, the number is the points.
  const tileY = 680, gap = 12, size = Math.floor((right - x - gap * 6) / 7);
  g.font = `700 20px ${MONO}`;
  g.fillStyle = "rgba(207,224,255,0.7)";
  spaced(g, "7 PROMPTS · RARER ANSWERS FLY HIGHER", x, tileY - 18, 2);
  r.rounds.forEach((round, i) => {
    const t = tk(round.tier);
    const bx = x + i * (size + gap);
    g.fillStyle = t ? t.c : "rgba(255,255,255,0.12)";
    rr(g, bx, tileY, size, size, 12);
    g.fill();
    g.fillStyle = t ? "#101c38" : "rgba(207,224,255,0.6)";
    g.font = `900 ${Math.round(size * 0.36)}px ${DISPLAY}`;
    g.textAlign = "center";
    g.fillText(t ? String(t.p) : "–", bx + size / 2, tileY + size * 0.62);
    g.textAlign = "left";
  });
  // Tier legend for the tiers that appear.
  const seen = [...new Set(r.rounds.map((x) => x.tier).filter(Boolean))].map((k) => tk(k)!).sort((a, b) => b.p - a.p);
  let lx = x, ly = tileY + size + 44;
  g.font = `700 20px ${MONO}`;
  for (const t of seen) {
    const label = t.n.toUpperCase();
    const w = g.measureText(label).width + 34;
    if (lx + w > right) {
      lx = x;
      ly += 34;
    }
    g.fillStyle = t.c;
    rr(g, lx, ly - 16, 18, 18, 4);
    g.fill();
    g.fillStyle = "rgba(230,239,255,0.85)";
    g.fillText(label, lx + 26, ly);
    lx += w + 18;
  }

  // A fun fact about the height reached.
  const alt = r.score * KM;
  const fact = [...FACTS].reverse().find(([k, t]) => k <= alt && t !== t.toUpperCase());
  if (fact) {
    const fy0 = Math.max(ly + 70, 930);
    g.font = `700 20px ${MONO}`;
    g.fillStyle = "rgba(207,224,255,0.7)";
    spaced(g, `AT ${String(fact[0])} KM UP`, x, fy0, 2);
    g.font = `600 34px ${DISPLAY}`;
    g.fillStyle = "#fff";
    const t = fact[1];
    g.fillText(t.charAt(0).toUpperCase() + t.slice(1) + ".", x, fy0 + 44, right - x);
  }

  // ---- Footer call to action.
  const fy = 1060, fh = 220;
  g.fillStyle = "rgba(5,10,26,0.72)";
  rr(g, 260, fy, right - 260, fh, 22);
  g.fill();
  g.strokeStyle = "rgba(124,196,255,0.7)";
  g.lineWidth = 3;
  g.stroke();
  g.fillStyle = "#fff";
  g.font = `900 58px ${DISPLAY}`;
  g.fillText("Can you climb higher?", 296, fy + 86, right - 296 - 30);
  g.font = `500 28px ${DISPLAY}`;
  g.fillStyle = "#cfe0ff";
  g.fillText("A free daily ACT & SAT game. 7 prompts, 25 seconds each.", 296, fy + 132, right - 296 - 30);
  g.font = `800 30px ${MONO}`;
  g.fillStyle = "#7cc4ff";
  g.fillText("aptoraprep.com/actillion", 296, fy + 184);

  return new Promise((res, rej) => c.toBlob((b) => (b ? res(b) : rej(new Error("no image"))), "image/png"));
}
