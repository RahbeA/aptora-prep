import { useEffect, useRef } from "react";

export type AceMood = "idle" | "wave" | "cheer" | "think";

/**
 * Ace, drawn from the mascot SVG. He floats, blinks, follows the pointer with his eyes,
 * and reacts through `mood`. All motion stops for prefers-reduced-motion.
 */
export function Ace({
  mood = "idle",
  className = "",
  label = "Ace, the Aptora mascot",
}: {
  mood?: AceMood;
  className?: string;
  label?: string;
}) {
  const svg = useRef<SVGSVGElement>(null);
  const eyes = useRef<SVGGElement>(null);

  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let frame = 0;
    const move = (e: PointerEvent) => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        const box = svg.current?.getBoundingClientRect();
        if (!box || !eyes.current) return;
        const dx = e.clientX - (box.left + box.width / 2);
        const dy = e.clientY - (box.top + box.height * 0.42);
        const d = Math.hypot(dx, dy) || 1;
        const k = Math.min(1, d / 200);
        eyes.current.style.transform = `translate(${(dx / d) * 6 * k}px, ${(dy / d) * 5 * k}px)`;
      });
    };
    window.addEventListener("pointermove", move, { passive: true });
    return () => {
      window.removeEventListener("pointermove", move);
      cancelAnimationFrame(frame);
    };
  }, []);

  return (
    <svg ref={svg} viewBox="0 0 240 240" role="img" aria-label={label} className={`ace ace-${mood} ${className}`}>
      <ellipse className="ace-shadow" cx="120" cy="210" rx="59" ry="8" fill="#3478F6" opacity=".16" />
      <g className="ace-body">
        <rect x="76" y="159" width="38" height="40" rx="19" fill="#2460D2" />
        <rect x="126" y="159" width="38" height="40" rx="19" fill="#2460D2" />
        <rect className="ace-arm-left" x="43" y="108" width="30" height="63" rx="15" fill="#3478F6" />
        <rect className="ace-arm-right" x="167" y="108" width="30" height="63" rx="15" fill="#3478F6" />
        <rect x="62" y="48" width="116" height="138" rx="55" fill="#3478F6" />
        <rect x="77" y="70" width="86" height="61" rx="29" fill="#EDF3FF" />
        <g ref={eyes} className="ace-eyes">
          <ellipse className="ace-eye" cx="103" cy="99" rx="6" ry="11" fill="#101C38" />
          <ellipse className="ace-eye" cx="137" cy="99" rx="6" ry="11" fill="#101C38" />
        </g>
        <path className="ace-check" pathLength={1} d="M110 151 L119 158 L135 143" stroke="#fff" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" fill="none" />
      </g>
    </svg>
  );
}
