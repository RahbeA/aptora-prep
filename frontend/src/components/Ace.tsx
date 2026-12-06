import { useEffect, useImperativeHandle, useRef, type CSSProperties, type Ref } from "react";
import { AceController, type AceAccessory, type AceAction, type AceColor, type AceMood, type AceOptions } from "./ace/engine";

export { AceEngine, type AceAction, type AceMood } from "./ace/engine";
export type AceHandle = { play: (action: AceAction | AceMood) => void };

/**
 * Ace, the Aptora mascot, driven by the Ace animation engine (./ace/engine.ts).
 *
 *   <Ace intro="wave" />                       play once on mount
 *   <Ace onView="point" dir={-1} />            play once when scrolled into view, facing left
 *   <Ace name="sample" ref={ace} />            ace.current.play("correct")
 *   AceEngine.emit("correct", { target: "sample" })
 *
 * Marketing pages use the official colors (default). Inside the app, pass skin="student"
 * to show the student's chosen color and accessory.
 */
export function Ace({
  mood = "idle",
  intro,
  onView,
  dir = 1,
  track = true,
  interactive = true,
  name,
  skin = "official",
  color,
  accessory,
  className = "",
  style,
  label = "Ace, the Aptora mascot",
  ref,
}: {
  mood?: AceMood;
  intro?: AceAction | AceMood;
  onView?: AceAction | AceMood;
  dir?: 1 | -1;
  /** Eyes follow the pointer. */
  track?: boolean;
  /** Perks up on hover, plays a random action on click. */
  interactive?: boolean;
  /** Target for AceEngine.emit. */
  name?: string;
  skin?: "official" | "student";
  color?: AceColor;
  accessory?: AceAccessory;
  className?: string;
  style?: CSSProperties;
  label?: string;
  ref?: Ref<AceHandle>;
}) {
  const svg = useRef<SVGSVGElement>(null);
  const ctrl = useRef<AceController>(null);
  const opts: AceOptions = { mood, name, track, interactive, onView, intro, dir, skin, color, accessory };
  const latest = useRef(opts);
  latest.current = opts;

  useEffect(() => {
    ctrl.current = new AceController(svg.current!, latest.current);
    return () => {
      ctrl.current?.destroy();
      ctrl.current = null;
    };
  }, []);

  useEffect(() => {
    ctrl.current?.update(opts);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [mood, name, track, interactive, onView, intro, dir, skin, color, accessory]);

  useImperativeHandle(ref, () => ({ play: (a) => ctrl.current?.play(a) }), []);

  return (
    <svg
      ref={svg}
      viewBox="0 0 240 240"
      role="img"
      aria-label={label}
      className={`block overflow-visible ${interactive ? "cursor-pointer" : ""} ${className}`}
      style={style}
    >
      <ellipse data-k="shadow" cx="120" cy="210" rx="59" ry="8" fill="#3478F6" opacity=".16" />
      <g data-k="rig">
        <rect data-k="legL" x="76" y="159" width="38" height="40" rx="19" fill="#2460D2" />
        <rect data-k="legR" x="126" y="159" width="38" height="40" rx="19" fill="#2460D2" />
        <rect data-k="armL" x="43" y="108" width="30" height="63" rx="15" fill="#3478F6" />
        <rect data-k="armR" x="167" y="108" width="30" height="63" rx="15" fill="#3478F6" />
        <rect data-k="body" x="62" y="48" width="116" height="138" rx="55" fill="#3478F6" />
        <rect x="77" y="70" width="86" height="61" rx="29" fill="#EDF3FF" />
        <g data-k="eyes">
          <ellipse data-k="eyeL" cx="103" cy="99" rx="6" ry="11" fill="#101C38" />
          <ellipse data-k="eyeR" cx="137" cy="99" rx="6" ry="11" fill="#101C38" />
        </g>
        <g data-k="acc" />
        <path data-k="check" pathLength={1} strokeDasharray="1" strokeDashoffset="0" d="M110 151 L119 158 L135 143" stroke="#fff" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" fill="none" />
      </g>
    </svg>
  );
}
