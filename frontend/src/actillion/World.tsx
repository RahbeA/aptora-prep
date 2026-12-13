import { FACTS, rnd, sky } from "./data";
import { Icon } from "./Icon";
import { MONO } from "./styles";

export type Cam = { a: number; sp: number; an: number };

/**
 * The world behind the game, built from the camera like the design's vals():
 * sky gradient, stars, dust, clouds, planes and satellites, speed streaks, the ground,
 * the altitude ruler and altitude facts. Everything is placed with `top` from the camera,
 * so moving the camera scrolls the whole world past Ace.
 */
export function World({ cam, vel, view, ph }: { cam: Cam; vel: number; view: string; ph: boolean }) {
  const span = cam.sp;
  const high = cam.a + span * cam.an;
  const low = high - span;
  const yOf = (a: number) => (((high - a) / span) * 100).toFixed(2) + "%";
  const yp = (a: number) => ((high - a) / span) * 100;
  const band: [number, number][] = ["count", "q"].includes(view) ? [[30, 72]] : view === "rev" ? [[13, 24], [80, 94]] : [];
  const facts = FACTS.filter((f) => band.some(([a, b]) => yp(f[0]) >= a && yp(f[0]) <= b)).map((f, i) => ({
    t: f[1],
    top: yOf(f[0]),
    left: i % 2 && ph ? "auto" : ph ? "10px" : "auto",
    right: ph ? (i % 2 ? "52px" : "auto") : "76px",
    w: /^[A-Z ]+[A-Z:]/.test(f[1]) ? 800 : 500,
  }));
  const step = span > 6 ? (span > 20 ? 5 : 2) : 1;
  const ruler = ["count", "q", "fly", "rev"].includes(view);
  const ticks: { top: string; t: string }[] = [];
  if (ruler) for (let a = Math.ceil(low / step) * step; a < high; a += step) if (a >= 0 && (high - a) / span > 0.1) ticks.push({ top: yOf(a), t: a + " km" });
  const clouds = [];
  for (let k = Math.max(1, Math.floor(low / 0.8)); k * 0.8 < Math.min(high + 0.5, 12.5); k++) {
    const a = k * 0.8 + rnd(k, 1) * 0.4, w = 70 + rnd(k, 2) * 110, thin = a > 6;
    clouds.push({
      k, top: yOf(a), left: (rnd(k, 3) * 92 - 8).toFixed(1) + "%", w: Math.round(thin ? w * 1.5 : w) + "px",
      h: Math.round(thin ? w * 0.12 : w * 0.32) + "px", op: thin ? 0.55 : 0.9,
      sh: thin ? "none" : "18px -10px 0 4px rgba(255,255,255,0.9),-14px -6px 0 0 rgba(255,255,255,0.85)",
    });
  }
  const motes = [];
  if (view !== "home")
    for (let k = Math.floor(Math.max(0.2, low) / 0.3); k * 0.3 < high; k++) {
      const a = k * 0.3 + rnd(k, 4) * 0.25;
      if (a < 0.2) continue;
      const sz = 1.5 + rnd(k, 5) * 2;
      motes.push({ k, top: yOf(a), left: (rnd(k, 6) * 100).toFixed(1) + "%", s: sz.toFixed(1) + "px", h: (sz + vel * 26).toFixed(1) + "px", op: 0.35 + Math.min(0.5, a / 60) + vel * 0.2 });
    }
  const objs = ([[10.6, "72%", "plane", 26], [33, "20%", "circle-dot", 22], [104, "64%", "satellite", 30]] as const)
    .filter((x) => x[0] > low && x[0] < high)
    .map((x) => ({ top: yOf(x[0]), left: x[1], i: x[2], s: x[3] }));
  const skyBg = `linear-gradient(180deg,${sky(high)} 0%,${sky((high + low) / 2)} 50%,${sky(Math.max(0, low))} 100%)`;
  const stars = Math.max(0, Math.min(1, (cam.a - 25) / 35));
  const rulerW = ph ? "44px" : "60px";

  return (
    <div aria-hidden="true" style={{ position: "absolute", inset: 0, pointerEvents: "none", overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, background: skyBg }} />
      <div
        style={{
          position: "absolute", inset: 0, opacity: stars, backgroundPositionY: Math.round(cam.a * 9) + "px", backgroundSize: "260px 300px",
          backgroundImage:
            "radial-gradient(1.6px 1.6px at 12% 18%,#fff 60%,transparent 62%),radial-gradient(1.2px 1.2px at 68% 9%,#fff 60%,transparent 62%),radial-gradient(1.4px 1.4px at 84% 41%,#fff 60%,transparent 62%),radial-gradient(1px 1px at 33% 57%,#fff 60%,transparent 62%),radial-gradient(1.6px 1.6px at 52% 77%,#fff 60%,transparent 62%),radial-gradient(1.1px 1.1px at 8% 86%,#fff 60%,transparent 62%),radial-gradient(1.3px 1.3px at 91% 72%,#fff 60%,transparent 62%),radial-gradient(1px 1px at 44% 31%,#fff 60%,transparent 62%)",
        }}
      />
      <div style={{ position: "absolute", inset: 0, background: "repeating-linear-gradient(180deg,rgba(255,255,255,0.035) 0 1px,transparent 1px 4px)" }} />
      {motes.map((m) => (
        <span key={"m" + m.k} style={{ position: "absolute", top: m.top, left: m.left, width: m.s, height: m.h, borderRadius: 99, background: "#fff", opacity: m.op }} />
      ))}
      {clouds.map((c) => (
        <span key={"c" + c.k} style={{ position: "absolute", top: c.top, left: c.left, width: c.w, height: c.h, borderRadius: 999, background: "#fff", opacity: c.op, boxShadow: c.sh }} />
      ))}
      {objs.map((b) => (
        <span key={b.i} style={{ position: "absolute", top: b.top, left: b.left, display: "flex", color: "#e6efff", opacity: 0.85 }}>
          <Icon i={b.i} size={b.s} />
        </span>
      ))}
      <div
        className="act-streaks"
        style={{
          position: "absolute", inset: 0, opacity: vel * 0.9,
          backgroundImage:
            "linear-gradient(180deg,rgba(255,255,255,0),rgba(255,255,255,0.8),rgba(255,255,255,0)),linear-gradient(180deg,rgba(255,255,255,0),rgba(255,255,255,0.6),rgba(255,255,255,0)),linear-gradient(180deg,rgba(255,255,255,0),rgba(255,255,255,0.7),rgba(255,255,255,0)),linear-gradient(180deg,rgba(255,255,255,0),rgba(255,255,255,0.5),rgba(255,255,255,0)),linear-gradient(180deg,rgba(255,255,255,0),rgba(255,255,255,0.75),rgba(255,255,255,0)),linear-gradient(180deg,rgba(255,255,255,0),rgba(255,255,255,0.55),rgba(255,255,255,0))",
          backgroundSize: "2px 150px,1.5px 110px,2px 190px,1.5px 90px,2px 170px,1.5px 130px",
          backgroundRepeat: "repeat-y",
          backgroundPositionX: "9%,23%,41%,63%,79%,91%",
        }}
      />
      {low < 0 && (
        <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: ((0 - low) / span * 100).toFixed(2) + "%", background: "linear-gradient(180deg,#1f3a2e 0,#16283a 18px,#101c38 60px)", borderTop: "3px solid #2f5b46" }} />
      )}
      {ruler && (
        <div style={{ position: "absolute", top: 0, bottom: 0, right: 0, width: rulerW, borderLeft: "1px solid rgba(255,255,255,0.28)", background: "rgba(11,20,48,0.18)" }}>
          {ticks.map((k) => (
            <span key={k.t} style={{ position: "absolute", top: k.top, left: 0, right: 0, display: "flex", alignItems: "center", gap: 2, transform: "translateY(-50%)" }}>
              <span style={{ width: 6, height: 1, background: "#e6efff" }} />
              <span style={{ fontFamily: MONO, fontSize: 9, color: "#e6efff", background: "rgba(11,20,48,0.72)", padding: "0 2px", whiteSpace: "nowrap" }}>{k.t}</span>
            </span>
          ))}
        </div>
      )}
      {facts.map((f) => (
        <span
          key={f.t}
          style={{ position: "absolute", top: f.top, left: f.left, right: f.right, transform: "translateY(-50%)", display: "flex", alignItems: "center", gap: 6, fontFamily: MONO, fontSize: 11, letterSpacing: "0.04em", color: "#e6efff", whiteSpace: "nowrap" }}
        >
          <span style={{ width: 18, height: 1, background: "rgba(230,239,255,0.7)" }} />
          <span style={{ background: "rgba(11,20,48,0.72)", padding: "1px 6px", borderRadius: 4, fontWeight: f.w }}>{f.t}</span>
        </span>
      ))}
    </div>
  );
}
