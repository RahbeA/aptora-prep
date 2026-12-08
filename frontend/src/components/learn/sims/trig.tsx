import { useState } from "react";
import { goalsOf, modesOf, num, Readout, Segmented, SimFrame, SimSlider, Stage, str, useSvgDrag } from "./frame";
import { angleOf, ratios, show, triangleAngle, TRIG_MODES, trigTest, type TrigMode, type TrigState } from "./trig.math";
import type { EngineProps } from "./types";

const LABEL: Record<TrigMode, string> = { circle: "Unit circle", triangle: "Right triangle" };

function startOf(c: Record<string, unknown>, modes: TrigMode[]): TrigState {
  const s = (c.start ?? {}) as Record<string, unknown>;
  const mode = modes.includes(s.mode as TrigMode) ? (s.mode as TrigMode) : modes[0];
  const a = num(s.angle, 35);
  return { mode, angle: mode === "triangle" ? triangleAngle(a) : ((Math.round(a) % 360) + 360) % 360 };
}

/** A labelled tag in the picture, kept inside the view. */
function Tag({ x, y, t, c }: { x: number; y: number; t: string; c: string }) {
  const w = t.length * 8 + 18;
  const X = Math.max(w / 2 + 4, Math.min(476 - w / 2, x));
  const Y = Math.max(16, Math.min(422, y));
  return (
    <g>
      <rect x={X - w / 2} y={Y - 13} width={w} height="26" rx="8" fill="#fff" stroke={c} strokeWidth="1.5" />
      <text x={X} y={Y + 5} textAnchor="middle" fontSize="14" fontWeight="700" fill={c}>{t}</text>
    </g>
  );
}

/** Unit circle and right triangle: sin, cos and tan live. */
export default function TrigSim({ config, title, prompt }: EngineProps) {
  const modes = modesOf(TRIG_MODES, config.modes);
  const goals = goalsOf(config.goals);
  const [s, setS] = useState(() => startOf(config, modes));
  const C = s.mode === "circle";
  const t = s.angle;
  const { sin, cos, tan } = ratios(t);
  const O: [number, number] = C ? [240, 220] : [70, 360];
  const R = C ? 160 : 330;
  const px = O[0] + R * cos, py = O[1] - R * sin;
  const ar = C ? 38 : 52;
  const setAngle = (a: number) => setS((o) => ({ ...o, angle: o.mode === "triangle" ? triangleAngle(a) : a }));
  const turn = ([x, y]: [number, number]) => {
    let a = angleOf(x - O[0], O[1] - y);
    if (!C) a = a > 180 ? 5 : triangleAngle(a);
    setS((o) => ({ ...o, angle: a }));
  };
  const drag = useSvgDrag(480, 440, (p) => { turn(p); return true; }, turn);
  const H = 10;
  const tags = [<Tag key="a" x={O[0] + (C ? 62 : 84)} y={O[1] - (C ? (sin < 0 ? -28 : 28) : 28)} t={`${t}°`} c="#101c38" />];
  if (Math.abs(cos) > 0.2) tags.push(<Tag key="c" x={(O[0] + px) / 2} y={O[1] + (sin < 0 && C ? -24 : 26)} t={C ? "cos" : `adjacent ${(H * cos).toFixed(1)}`} c="#92400e" />);
  if (Math.abs(sin) > 0.2) tags.push(<Tag key="s" x={px + (cos < 0 && C ? -34 : C ? 34 : 64)} y={(O[1] + py) / 2} t={C ? "sin" : `opposite ${(H * sin).toFixed(1)}`} c="#1d4ed8" />);
  if (!C) tags.push(<Tag key="h" x={(O[0] + px) / 2 - 62} y={(O[1] + py) / 2 - 26} t="hypotenuse 10" c="#101c38" />);
  const quick = C ? [30, 45, 60, 90] : [15, 30, 45, 60];

  return (
    <SimFrame title={title} prompt={prompt} goals={goals} test={(w) => trigTest(w, s)} onReset={() => setS(startOf(config, modes))}
      win={str(config.win, C ? `At ${t}° the two sides are the same length, so tan is exactly 1.` : `sin ${t}° is the opposite side over the hypotenuse, ${show(sin)}. That ratio holds for every right triangle with this angle.`)}
      visual={<>
        <Segmented label="View" value={s.mode} options={modes.map((m) => ({ value: m, label: LABEL[m] }))}
          onChange={(mode) => setS((o) => ({ mode, angle: mode === "triangle" ? triangleAngle(o.angle) : o.angle }))} />
        <Stage className="max-w-[560px] self-center">
          <svg {...drag} viewBox="0 0 480 440" role="img" aria-label={`Angle ${t} degrees. sin ${show(sin)}, cos ${show(cos)}, tan ${tan === null ? "undefined" : show(tan)}`}
            className="block h-auto w-full cursor-grab touch-none select-none">
            {C && (
              <g>
                <path d="M20 220H460M240 10V430" stroke="#94a3b8" strokeWidth="1.5" />
                <circle cx="240" cy="220" r="160" fill="none" stroke="#101c38" strokeWidth="2.5" />
                <text x="408" y="240" fontSize="13" fill="#475569">1</text>
                <text x="248" y="52" fontSize="13" fill="#475569">1</text>
              </g>
            )}
            <path d={`M${O[0]} ${O[1]}L${px} ${O[1]}L${px} ${py}Z`} fill="#eef4ff" />
            <line x1={O[0]} y1={O[1]} x2={px} y2={O[1]} stroke="#b45309" strokeWidth="6" strokeLinecap="round" />
            <line x1={px} y1={O[1]} x2={px} y2={py} stroke="#2563eb" strokeWidth="6" strokeLinecap="round" />
            <line x1={O[0]} y1={O[1]} x2={px} y2={py} stroke="#101c38" strokeWidth="4" strokeLinecap="round" />
            {t > 0 && <path d={`M${O[0] + ar} ${O[1]}A${ar} ${ar} 0 ${t > 180 ? 1 : 0} 0 ${O[0] + ar * cos} ${O[1] - ar * sin}`} fill="none" stroke="#101c38" strokeWidth="2.5" />}
            {tags}
            <circle cx={px} cy={py} r="22" fill="#2563eb" opacity="0.16" />
            <circle cx={px} cy={py} r="11" fill="#2563eb" stroke="#fff" strokeWidth="3" />
          </svg>
        </Stage>
      </>}
      side={<>
        <div className="grid grid-cols-3 gap-2">
          <Readout label="sin" value={show(sin)} note={C ? "height" : "opp ÷ hyp"} color="#1d4ed8" />
          <Readout label="cos" value={show(cos)} note={C ? "width" : "adj ÷ hyp"} color="#92400e" />
          <Readout label="tan" value={show(tan)} note={tan === null ? "undefined" : C ? "sin ÷ cos" : "opp ÷ adj"} />
        </div>
        <div className="flex flex-col gap-2.5">
          <SimSlider label="Angle" value={t} min={C ? 0 : 5} max={C ? 359 : 85} onChange={setAngle} show={(v) => `${v}°`} />
          <Segmented label="Common angles" dark={false} value={t} onChange={setAngle} options={quick.map((a) => ({ value: a, label: `${a}°` }))} />
        </div>
      </>}
    />
  );
}
