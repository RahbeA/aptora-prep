/**
 * Every drawn piece in the Aptora games, as React components. GENERATED from the design canvas: edit the art there, not here.
 *
 * Each component returns a <g>, so it drops into any scene <svg>:
 *   <g transform="translate(120 80)"><Flip pose="rush" /></g>
 * For a picture outside a scene, use the wrapper, which adds the <svg> and the right viewBox:
 *   <Sprite name="face-riley" pose="win" className="size-20" label="Riley" />
 *
 * Ace is NOT here on purpose. Always use components/Ace.tsx for Ace.
 */
import type { ComponentProps, ComponentType, CSSProperties } from "react";


export type TrapPose = "walk" | "rush" | "hurt" | "slowed" | "beaten";
export type BossPose = "idle" | "gloat" | "hurt" | "beaten" | "final";
export type KartPose = "drive" | "boost" | "mud";
export type FacePose = "calm" | "win" | "lose";
export type BoatPose = "sail" | "surge" | "slow";
export type TowerPose = "idle" | "fire";
export type PadPose = "open" | "ready" | "taken";
export type BasePose = "ok" | "hurt" | "lost";

/** Flip. Drops minus signs. The little sibling of the Sign Snatcher. Used in: Tower defense. */
export function Flip({ pose = "walk", f1 = 0, f2 = 0 }: { pose?: TrapPose; f1?: number; f2?: number }) {
  return (
    <g>
      <ellipse cx="0" cy="31" rx="27" ry="7" fill="#101c38" opacity="0.22"/>
      <g transform={`translate(0 ${f1})`}>
        <ellipse cx="-11" cy="27" rx="9" ry="5.5" fill="#2e1a6b"/>
      </g>
      <g transform={`translate(0 ${f2})`}>
        <ellipse cx="11" cy="27" rx="9" ry="5.5" fill="#2e1a6b"/>
      </g>
      <path d="M-16 -20V-38M-24 -29H-8M8 -30H24" fill="none" stroke="#fbbf24" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
      <rect x="-37" y="-4" width="15" height="11" rx="5.5" fill="#7c53e6" stroke="#2e1a6b" strokeWidth="3"/>
      <rect x="22" y="-4" width="15" height="11" rx="5.5" fill="#7c53e6" stroke="#2e1a6b" strokeWidth="3"/>
      <rect x="-25" y="-22" width="50" height="48" rx="16" fill="#6a3fd8" stroke="#2e1a6b" strokeWidth="3.5"/>
      <rect x="25" y="-12" width="22" height="8" rx="4" fill="#fff" stroke="#2e1a6b" strokeWidth="3"/>
      {(pose === "walk" || pose === "rush") && (
        <>
          <path d="M-14 -7L-3 -2A6 6 0 0 1 -14 0ZM14 -7L3 -2A6 6 0 0 0 14 0Z" fill="#fcd34d"/>
        </>
      )}
      {pose === "walk" && (
        <>
          <path d="M-8 13H8" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "rush" && (
        <>
          <path d="M-10 9H10Q9 19 0 19Q-9 19 -10 9Z" fill="#fff"/>
        </>
      )}
      {pose === "slowed" && (
        <>
          <path d="M-14 -3H-3A5.5 5.5 0 0 1 -14 -3ZM14 -3H3A5.5 5.5 0 0 0 14 -3Z" fill="#fcd34d"/>
          <path d="M-8 14q4 -4 8 0t8 0" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "hurt" && (
        <>
          <path d="M-14 -9l8 5l-8 5M14 -9l-8 5l8 5" fill="none" stroke="#fcd34d" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <circle cx="0" cy="12" r="4.5" fill="#fff"/>
        </>
      )}
      {pose === "beaten" && (
        <>
          <path d="M-14 -9l10 10m0 -10l-10 10M4 -9l10 10m0 -10l-10 10" fill="none" stroke="#fcd34d" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-9 14q4.5 -6 9 0t9 0" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "rush" && (
        <>
          <path d="M-40 30q-9 -2 -6 -9q8 -5 12 2q6 4 0 8zM38 32q-5 -3 -2 -8q7 -3 9 3q3 4 -2 6z" fill="#e9d3a2" stroke="#c99c5c" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "slowed" && (
        <>
          <path d="M-32 33Q-34 24 -24 26Q-18 18 -10 25Q-2 19 5 25Q13 18 20 26Q33 23 32 33Z" fill="#f9a8d4" stroke="#be3a83" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "hurt" && (
        <>
          <path d="M-36 -24L-46 -32M-38 -8L-50 -8M33 -26L43 -35M40 10L51 12" fill="none" stroke="#f59e0b" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "beaten" && (
        <>
          <path d="M-38.0 -44.0 L-35.9 -38.9 L-30.4 -38.5 L-34.6 -34.9 L-33.3 -29.5 L-38.0 -32.4 L-42.7 -29.5 L-41.4 -34.9 L-45.6 -38.5 L-40.1 -38.9Z" fill="#fcd34d" stroke="#101c38" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M10.0 -64.0 L12.1 -58.9 L17.6 -58.5 L13.4 -54.9 L14.7 -49.5 L10.0 -52.4 L5.3 -49.5 L6.6 -54.9 L2.4 -58.5 L7.9 -58.9Z" fill="#fcd34d" stroke="#101c38" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M38.0 -46.0 L40.1 -40.9 L45.6 -40.5 L41.4 -36.9 L42.7 -31.5 L38.0 -34.4 L33.3 -31.5 L34.6 -36.9 L30.4 -40.5 L35.9 -40.9Z" fill="#fcd34d" stroke="#101c38" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
    </g>
  );
}

/** Halfsy. Multiplies the first term and skips the second. Half of it isn’t filled in. Used in: Tower defense. */
export function Halfsy({ pose = "walk", f1 = 0, f2 = 0 }: { pose?: TrapPose; f1?: number; f2?: number }) {
  return (
    <g>
      <ellipse cx="0" cy="31" rx="27" ry="7" fill="#101c38" opacity="0.22"/>
      <g transform={`translate(0 ${f1})`}>
        <ellipse cx="-11" cy="27" rx="9" ry="5.5" fill="#7c2d12"/>
      </g>
      <g transform={`translate(0 ${f2})`}>
        <ellipse cx="11" cy="27" rx="9" ry="5.5" fill="#7c2d12"/>
      </g>
      <path d="M-32 -20Q-40 0 -32 20" fill="none" stroke="#f97316" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M32 -20Q40 0 32 20" fill="none" stroke="#f97316" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" strokeDasharray="1 10"/>
      <path d="M0 -26H-12A14 14 0 0 0 -26 -12V12A14 14 0 0 0 -12 26H0Z" fill="#f97316" stroke="#7c2d12" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M0 -26H12A14 14 0 0 1 26 -12V12A14 14 0 0 1 12 26H0Z" fill="#fff3e6" stroke="#7c2d12" strokeWidth="3.5" strokeDasharray="6 5"/>
      {(pose === "walk" || pose === "rush") && (
        <>
          <circle cx="-12" cy="-5" r="8" fill="#fff"/>
          <circle cx="-10" cy="-4" r="3.6" fill="#101c38"/>
        </>
      )}
      {(pose === "walk" || pose === "rush" || pose === "slowed") && (
        <>
          <path d="M7 -5H17" fill="none" stroke="#7c2d12" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "walk" && (
        <>
          <path d="M-15 12Q-8 18 0 13" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "rush" && (
        <>
          <path d="M-17 10Q-8 12 0 10Q-1 20 -8 20Q-15 19 -17 10Z" fill="#fff"/>
        </>
      )}
      {pose === "slowed" && (
        <>
          <path d="M-20 -5A8 8 0 0 0 -4 -5Z" fill="#fff"/>
          <circle cx="-11" cy="-2" r="3" fill="#101c38"/>
          <path d="M-16 15q4 -5 8 0t7 -1" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "hurt" && (
        <>
          <path d="M-17 -11l8 6l-8 6" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M17 -11l-8 6l8 6" fill="none" stroke="#7c2d12" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <circle cx="-9" cy="13" r="4.5" fill="#fff"/>
        </>
      )}
      {pose === "beaten" && (
        <>
          <path d="M-17 -10l10 10m0 -10l-10 10" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M8 -10l10 10m0 -10l-10 10" fill="none" stroke="#7c2d12" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-16 15q4 -5 8 0t7 -1" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "rush" && (
        <>
          <path d="M-40 30q-9 -2 -6 -9q8 -5 12 2q6 4 0 8zM38 32q-5 -3 -2 -8q7 -3 9 3q3 4 -2 6z" fill="#e9d3a2" stroke="#c99c5c" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "slowed" && (
        <>
          <path d="M-32 33Q-34 24 -24 26Q-18 18 -10 25Q-2 19 5 25Q13 18 20 26Q33 23 32 33Z" fill="#f9a8d4" stroke="#be3a83" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "hurt" && (
        <>
          <path d="M-36 -24L-46 -32M-38 -8L-50 -8M33 -26L43 -35M40 10L51 12" fill="none" stroke="#f59e0b" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "beaten" && (
        <>
          <path d="M-38.0 -44.0 L-35.9 -38.9 L-30.4 -38.5 L-34.6 -34.9 L-33.3 -29.5 L-38.0 -32.4 L-42.7 -29.5 L-41.4 -34.9 L-45.6 -38.5 L-40.1 -38.9Z" fill="#fcd34d" stroke="#101c38" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M10.0 -64.0 L12.1 -58.9 L17.6 -58.5 L13.4 -54.9 L14.7 -49.5 L10.0 -52.4 L5.3 -49.5 L6.6 -54.9 L2.4 -58.5 L7.9 -58.9Z" fill="#fcd34d" stroke="#101c38" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M38.0 -46.0 L40.1 -40.9 L45.6 -40.5 L41.4 -36.9 L42.7 -31.5 L38.0 -34.4 L33.3 -31.5 L34.6 -36.9 L30.4 -40.5 L35.9 -40.9Z" fill="#fcd34d" stroke="#101c38" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
    </g>
  );
}

/** Wobble. Divides part of a side and leaves the rest. Leans because it isn’t balanced. Used in: Tower defense. */
export function Wobble({ pose = "walk", f1 = 0, f2 = 0 }: { pose?: TrapPose; f1?: number; f2?: number }) {
  return (
    <g>
      <ellipse cx="0" cy="31" rx="27" ry="7" fill="#101c38" opacity="0.22"/>
      <g transform={`translate(0 ${f1})`}>
        <ellipse cx="-11" cy="27" rx="9" ry="5.5" fill="#064e47"/>
      </g>
      <g transform={`translate(0 ${f2})`}>
        <ellipse cx="11" cy="27" rx="9" ry="5.5" fill="#064e47"/>
      </g>
      <path d="M-4 -24V-30" fill="none" stroke="#064e47" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
      <circle cx="-2" cy="-48" r="4" fill="#5eead4" stroke="#064e47" strokeWidth="2.5"/>
      <path d="M-15 -43L9 -36" fill="none" stroke="#064e47" strokeWidth="8" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M-15 -43L9 -36" fill="none" stroke="#5eead4" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
      <circle cx="-4" cy="-31" r="4" fill="#5eead4" stroke="#064e47" strokeWidth="2.5"/>
      <path d="M-22 26L-28 -20Q-28 -26 -22 -25L22 -12Q27 -10 27 -5V26Q27 28 24 28H-18Q-22 28 -22 26Z" fill="#0f9b8e" stroke="#064e47" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
      {(pose === "walk" || pose === "rush") && (
        <>
          <circle cx="-12" cy="-4" r="9" fill="#fff"/>
          <circle cx="-10" cy="-3" r="4" fill="#101c38"/>
          <circle cx="12" cy="2" r="6" fill="#fff"/>
          <circle cx="13" cy="3" r="2.8" fill="#101c38"/>
        </>
      )}
      {pose === "walk" && (
        <>
          <path d="M-12 15L12 19" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "rush" && (
        <>
          <path d="M-13 12L13 15Q11 25 0 23Q-12 22 -13 12Z" fill="#fff"/>
        </>
      )}
      {pose === "slowed" && (
        <>
          <path d="M-21 -4A9 9 0 0 0 -3 -4ZM6 2A6 6 0 0 0 18 2Z" fill="#fff"/>
          <circle cx="-11" cy="-1" r="3" fill="#101c38"/>
          <circle cx="12" cy="4" r="2.2" fill="#101c38"/>
          <path d="M-12 16q5 -4 11 1t11 2" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "hurt" && (
        <>
          <path d="M-19 -9l9 6l-9 6M18 -3l-7 5l7 5" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <circle cx="0" cy="17" r="4.5" fill="#fff"/>
        </>
      )}
      {pose === "beaten" && (
        <>
          <path d="M-18 -10l11 11m0 -11l-11 11M8 -3l8 8m0 -8l-8 8" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-12 16q5 -4 11 1t11 2" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "rush" && (
        <>
          <path d="M-40 30q-9 -2 -6 -9q8 -5 12 2q6 4 0 8zM38 32q-5 -3 -2 -8q7 -3 9 3q3 4 -2 6z" fill="#e9d3a2" stroke="#c99c5c" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "slowed" && (
        <>
          <path d="M-32 33Q-34 24 -24 26Q-18 18 -10 25Q-2 19 5 25Q13 18 20 26Q33 23 32 33Z" fill="#f9a8d4" stroke="#be3a83" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "hurt" && (
        <>
          <path d="M-36 -24L-46 -32M-38 -8L-50 -8M33 -26L43 -35M40 10L51 12" fill="none" stroke="#f59e0b" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "beaten" && (
        <>
          <path d="M-38.0 -44.0 L-35.9 -38.9 L-30.4 -38.5 L-34.6 -34.9 L-33.3 -29.5 L-38.0 -32.4 L-42.7 -29.5 L-41.4 -34.9 L-45.6 -38.5 L-40.1 -38.9Z" fill="#fcd34d" stroke="#101c38" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M10.0 -64.0 L12.1 -58.9 L17.6 -58.5 L13.4 -54.9 L14.7 -49.5 L10.0 -52.4 L5.3 -49.5 L6.6 -54.9 L2.4 -58.5 L7.9 -58.9Z" fill="#fcd34d" stroke="#101c38" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M38.0 -46.0 L40.1 -40.9 L45.6 -40.5 L41.4 -36.9 L42.7 -31.5 L38.0 -34.4 L33.3 -31.5 L34.6 -36.9 L30.4 -40.5 L35.9 -40.9Z" fill="#fcd34d" stroke="#101c38" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
    </g>
  );
}

/** The Sign Snatcher. Steals every minus sign you drop. Purple so it reads as Flip’s big sibling. Used in: Boss level. */
export function SignSnatcher({ pose = "idle" }: { pose?: BossPose }) {
  return (
    <g>
      <ellipse cx="120" cy="214" rx="78" ry="9" fill="#000000" opacity="0.3"/>
      {pose === "final" && (
        <>
          <circle cx="120" cy="120" r="104" fill="#a78bfa" opacity="0.28"/>
        </>
      )}
      <rect x="76" y="186" width="36" height="28" rx="14" fill="#3d2190"/>
      <rect x="128" y="186" width="36" height="28" rx="14" fill="#3d2190"/>
      {(pose === "idle" || pose === "gloat" || pose === "hurt" || pose === "final") && (
        <>
          <path d="M62 62V30M46 46H78M178 62V30M162 46H194" fill="none" stroke="#f59e0b" strokeWidth="12" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "beaten" && (
        <>
          <path d="M62 66L54 38M42 55L73 47M178 66L190 40M166 47L199 58" fill="none" stroke="#f59e0b" strokeWidth="12" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      <rect x="44" y="56" width="152" height="146" rx="46" fill="#6a3fd8"/>
      <rect x="44" y="128" width="152" height="74" rx="46" fill="#5730bb"/>
      <rect x="44" y="56" width="152" height="146" rx="46" fill="none" stroke="#2e1a6b" strokeWidth="6"/>
      <rect x="68" y="86" width="104" height="54" rx="27" fill="#1d1746"/>
      {pose === "idle" && (
        <>
          <path d="M86 100L112 110A13 13 0 0 1 86 112ZM154 100L128 110A13 13 0 0 0 154 112Z" fill="#fcd34d"/>
          <path d="M102 166H138" fill="none" stroke="#fff" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "gloat" && (
        <>
          <path d="M86 100L112 108A13 13 0 0 1 86 112ZM154 100L128 108A13 13 0 0 0 154 112Z" fill="#fcd34d"/>
          <path d="M94 156H146Q142 182 120 182Q98 182 94 156Z" fill="#fff"/>
          <path d="M107 157V181M120 157V182M133 157V181" fill="none" stroke="#5730bb" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "final" && (
        <>
          <path d="M82 98L113 109A14 14 0 0 1 82 114ZM158 98L127 109A14 14 0 0 0 158 114Z" fill="#fde68a"/>
          <path d="M100 168Q120 158 140 168" fill="none" stroke="#fff" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "hurt" && (
        <>
          <path d="M88 102l20 11l-20 11M152 102l-20 11l20 11" fill="none" stroke="#fcd34d" strokeWidth="7" strokeLinecap="round" strokeLinejoin="round"/>
          <ellipse cx="120" cy="170" rx="12" ry="10" fill="#fff"/>
        </>
      )}
      {pose === "beaten" && (
        <>
          <path d="M88 102l20 20m0 -20l-20 20M132 102l20 20m0 -20l-20 20" fill="none" stroke="#fcd34d" strokeWidth="7" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M98 170q11 -10 22 0t22 0" fill="none" stroke="#fff" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {(pose === "idle" || pose === "gloat" || pose === "hurt" || pose === "final") && (
        <>
          <rect x="14" y="128" width="46" height="26" rx="13" fill="#7c53e6" stroke="#2e1a6b" strokeWidth="5"/>
          <rect x="180" y="128" width="46" height="26" rx="13" fill="#7c53e6" stroke="#2e1a6b" strokeWidth="5"/>
          <rect x="4" y="106" width="50" height="16" rx="8" fill="#fff" stroke="#2e1a6b" strokeWidth="4"/>
          <rect x="186" y="106" width="50" height="16" rx="8" fill="#fff" stroke="#2e1a6b" strokeWidth="4"/>
        </>
      )}
      {pose === "beaten" && (
        <>
          <rect x="24" y="150" width="40" height="26" rx="13" fill="#7c53e6" stroke="#2e1a6b" strokeWidth="5"/>
          <rect x="176" y="150" width="40" height="26" rx="13" fill="#7c53e6" stroke="#2e1a6b" strokeWidth="5"/>
          <rect x="3" y="202" width="50" height="16" rx="8" fill="#fff" stroke="#2e1a6b" strokeWidth="4"/>
          <rect x="187" y="204" width="50" height="16" rx="8" fill="#fff" stroke="#2e1a6b" strokeWidth="4"/>
        </>
      )}
    </g>
  );
}

/** Riley’s kart. Seen from behind. One stripe on the helmet, R on the plate. Used in: Kart race. */
export function KartRiley({ pose = "drive" }: { pose?: KartPose }) {
  return (
    <g>
      <ellipse cx="0" cy="0" rx="116" ry="14" fill="#0f172a" opacity="0.28"/>
      {pose === "boost" && (
        <>
          <path d="M-46 -20Q-40 14 -28 22Q-18 10 -16 -20ZM46 -20Q40 14 28 22Q18 10 16 -20Z" fill="#f59e0b" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-37 -14Q-34 6 -28 11Q-23 4 -23 -14ZM37 -14Q34 6 28 11Q23 4 23 -14Z" fill="#fde68a"/>
        </>
      )}
      <rect x="-112" y="-60" width="40" height="60" rx="12" fill="#1f2937"/>
      <rect x="72" y="-60" width="40" height="60" rx="12" fill="#1f2937"/>
      <path d="M-100 -48H-84M-100 -34H-84M-100 -20H-84M84 -48H100M84 -34H100M84 -20H100" fill="none" stroke="#475569" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M-74 -18V-58Q-74 -74 -58 -74H58Q74 -74 74 -58V-18Z" fill="#c2410c" stroke="#101c38" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
      <rect x="-22" y="-62" width="44" height="36" rx="8" fill="#fff" stroke="#101c38" strokeWidth="5"/>
      <g transform="translate(0 -44)">
        <path d="M-7 9V-9H1Q8 -9 8 -3.5Q8 2 1 2H-7M1 2L8 9" fill="none" stroke="#101c38" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"/>
      </g>
      <circle cx="-54" cy="-36" r="9" fill="#fca5a5" stroke="#101c38" strokeWidth="4"/>
      <circle cx="54" cy="-36" r="9" fill="#fca5a5" stroke="#101c38" strokeWidth="4"/>
      <path d="M-46 -74Q-46 -120 0 -120Q46 -120 46 -74Z" fill="#fdba74" stroke="#101c38" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
      <circle cx="0" cy="-146" r="37" fill="#c2410c" stroke="#101c38" strokeWidth="6"/>
      <g transform="translate(0 -148) scale(0.94)">
        <path d="M-36 6H36" fill="none" stroke="#fff" strokeWidth="10" strokeLinecap="round" strokeLinejoin="round"/>
      </g>
      <rect x="-98" y="-100" width="196" height="14" rx="4" fill="#101c38"/>
      {pose === "mud" && (
        <>
          <ellipse cx="-70" cy="-60" rx="20" ry="14" fill="#7a5230"/>
          <ellipse cx="38" cy="-30" rx="24" ry="15" fill="#7a5230"/>
          <ellipse cx="22" cy="-160" rx="14" ry="11" fill="#7a5230"/>
          <ellipse cx="-30" cy="-98" rx="12" ry="8" fill="#7a5230"/>
          <circle cx="-104" cy="-104" r="8" fill="#7a5230"/>
          <circle cx="100" cy="-124" r="10" fill="#7a5230"/>
          <circle cx="84" cy="-150" r="6" fill="#7a5230"/>
        </>
      )}
    </g>
  );
}

/** Riley. Portrait for chips, the starting grid and standings. Used in: Kart race, Boat race. */
export function FaceRiley({ pose = "calm" }: { pose?: FacePose }) {
  return (
    <g>
      <path d="M-40 48Q-38 18 0 18Q38 18 40 48Z" fill="#fdba74" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
      <circle cx="0" cy="-8" r="34" fill="#c2410c" stroke="#101c38" strokeWidth="4"/>
      <path d="M-24 -8Q-24 -14 -18 -14H18Q24 -14 24 -8V4Q24 20 0 20Q-24 20 -24 4Z" fill="#f3c9a0" stroke="#101c38" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
      <g transform="translate(0 -28) scale(0.6)">
        <path d="M-36 6H36" fill="none" stroke="#fff" strokeWidth="10" strokeLinecap="round" strokeLinejoin="round"/>
      </g>
      {pose === "calm" && (
        <>
          <circle cx="-9" cy="-1" r="3.4" fill="#101c38"/>
          <circle cx="9" cy="-1" r="3.4" fill="#101c38"/>
          <path d="M-6 10H6" fill="none" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "win" && (
        <>
          <path d="M-13 0q4 -6 8 0M5 0q4 -6 8 0" fill="none" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-8 7H8Q7 15 0 15Q-7 15 -8 7Z" fill="#fff" stroke="#101c38" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "lose" && (
        <>
          <circle cx="-9" cy="0" r="3.4" fill="#101c38"/>
          <circle cx="9" cy="0" r="3.4" fill="#101c38"/>
          <path d="M-7 12q7 -6 14 0" fill="none" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-15 -6l8 -3M15 -6l-8 -3" fill="none" stroke="#101c38" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
    </g>
  );
}

/** Nova’s kart. Seen from behind. A star on the helmet, N on the plate. Used in: Kart race. */
export function KartNova({ pose = "drive" }: { pose?: KartPose }) {
  return (
    <g>
      <ellipse cx="0" cy="0" rx="116" ry="14" fill="#0f172a" opacity="0.28"/>
      {pose === "boost" && (
        <>
          <path d="M-46 -20Q-40 14 -28 22Q-18 10 -16 -20ZM46 -20Q40 14 28 22Q18 10 16 -20Z" fill="#f59e0b" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-37 -14Q-34 6 -28 11Q-23 4 -23 -14ZM37 -14Q34 6 28 11Q23 4 23 -14Z" fill="#fde68a"/>
        </>
      )}
      <rect x="-112" y="-60" width="40" height="60" rx="12" fill="#1f2937"/>
      <rect x="72" y="-60" width="40" height="60" rx="12" fill="#1f2937"/>
      <path d="M-100 -48H-84M-100 -34H-84M-100 -20H-84M84 -48H100M84 -34H100M84 -20H100" fill="none" stroke="#475569" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M-74 -18V-58Q-74 -74 -58 -74H58Q74 -74 74 -58V-18Z" fill="#0b7a70" stroke="#101c38" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
      <rect x="-22" y="-62" width="44" height="36" rx="8" fill="#fff" stroke="#101c38" strokeWidth="5"/>
      <g transform="translate(0 -44)">
        <path d="M-7 9V-9L7 9V-9" fill="none" stroke="#101c38" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"/>
      </g>
      <circle cx="-54" cy="-36" r="9" fill="#fca5a5" stroke="#101c38" strokeWidth="4"/>
      <circle cx="54" cy="-36" r="9" fill="#fca5a5" stroke="#101c38" strokeWidth="4"/>
      <path d="M-46 -74Q-46 -120 0 -120Q46 -120 46 -74Z" fill="#5eead4" stroke="#101c38" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
      <circle cx="0" cy="-146" r="37" fill="#0b7a70" stroke="#101c38" strokeWidth="6"/>
      <g transform="translate(0 -148) scale(1)">
        <path d="M0 -20L6 -6L21 -5L10 5L13 20L0 12L-13 20L-10 5L-21 -5L-6 -6Z" fill="#fff"/>
      </g>
      <rect x="-98" y="-100" width="196" height="14" rx="4" fill="#101c38"/>
      {pose === "mud" && (
        <>
          <ellipse cx="-70" cy="-60" rx="20" ry="14" fill="#7a5230"/>
          <ellipse cx="38" cy="-30" rx="24" ry="15" fill="#7a5230"/>
          <ellipse cx="22" cy="-160" rx="14" ry="11" fill="#7a5230"/>
          <ellipse cx="-30" cy="-98" rx="12" ry="8" fill="#7a5230"/>
          <circle cx="-104" cy="-104" r="8" fill="#7a5230"/>
          <circle cx="100" cy="-124" r="10" fill="#7a5230"/>
          <circle cx="84" cy="-150" r="6" fill="#7a5230"/>
        </>
      )}
    </g>
  );
}

/** Nova. Portrait for chips, the starting grid and standings. Used in: Kart race, Boat race. */
export function FaceNova({ pose = "calm" }: { pose?: FacePose }) {
  return (
    <g>
      <path d="M-40 48Q-38 18 0 18Q38 18 40 48Z" fill="#5eead4" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
      <circle cx="0" cy="-8" r="34" fill="#0b7a70" stroke="#101c38" strokeWidth="4"/>
      <path d="M-24 -8Q-24 -14 -18 -14H18Q24 -14 24 -8V4Q24 20 0 20Q-24 20 -24 4Z" fill="#8d5a3b" stroke="#101c38" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
      <g transform="translate(0 -28) scale(0.42)">
        <path d="M0 -20L6 -6L21 -5L10 5L13 20L0 12L-13 20L-10 5L-21 -5L-6 -6Z" fill="#fff"/>
      </g>
      {pose === "calm" && (
        <>
          <circle cx="-9" cy="-1" r="3.4" fill="#101c38"/>
          <circle cx="9" cy="-1" r="3.4" fill="#101c38"/>
          <path d="M-6 10H6" fill="none" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "win" && (
        <>
          <path d="M-13 0q4 -6 8 0M5 0q4 -6 8 0" fill="none" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-8 7H8Q7 15 0 15Q-7 15 -8 7Z" fill="#fff" stroke="#101c38" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "lose" && (
        <>
          <circle cx="-9" cy="0" r="3.4" fill="#101c38"/>
          <circle cx="9" cy="0" r="3.4" fill="#101c38"/>
          <path d="M-7 12q7 -6 14 0" fill="none" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-15 -6l8 -3M15 -6l-8 -3" fill="none" stroke="#101c38" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
    </g>
  );
}

/** Dex’s kart. Seen from behind. A bolt on the helmet, D on the plate. Used in: Kart race. */
export function KartDex({ pose = "drive" }: { pose?: KartPose }) {
  return (
    <g>
      <ellipse cx="0" cy="0" rx="116" ry="14" fill="#0f172a" opacity="0.28"/>
      {pose === "boost" && (
        <>
          <path d="M-46 -20Q-40 14 -28 22Q-18 10 -16 -20ZM46 -20Q40 14 28 22Q18 10 16 -20Z" fill="#f59e0b" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-37 -14Q-34 6 -28 11Q-23 4 -23 -14ZM37 -14Q34 6 28 11Q23 4 23 -14Z" fill="#fde68a"/>
        </>
      )}
      <rect x="-112" y="-60" width="40" height="60" rx="12" fill="#1f2937"/>
      <rect x="72" y="-60" width="40" height="60" rx="12" fill="#1f2937"/>
      <path d="M-100 -48H-84M-100 -34H-84M-100 -20H-84M84 -48H100M84 -34H100M84 -20H100" fill="none" stroke="#475569" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M-74 -18V-58Q-74 -74 -58 -74H58Q74 -74 74 -58V-18Z" fill="#6a3fd8" stroke="#101c38" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
      <rect x="-22" y="-62" width="44" height="36" rx="8" fill="#fff" stroke="#101c38" strokeWidth="5"/>
      <g transform="translate(0 -44)">
        <path d="M-7 9V-9H-1Q8 -9 8 0Q8 9 -1 9Z" fill="none" stroke="#101c38" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"/>
      </g>
      <circle cx="-54" cy="-36" r="9" fill="#fca5a5" stroke="#101c38" strokeWidth="4"/>
      <circle cx="54" cy="-36" r="9" fill="#fca5a5" stroke="#101c38" strokeWidth="4"/>
      <path d="M-46 -74Q-46 -120 0 -120Q46 -120 46 -74Z" fill="#c4b5fd" stroke="#101c38" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
      <circle cx="0" cy="-146" r="37" fill="#6a3fd8" stroke="#101c38" strokeWidth="6"/>
      <g transform="translate(0 -148) scale(1)">
        <path d="M6 -24L-15 4H-2L-8 24L16 -6H3Z" fill="#fff"/>
      </g>
      <rect x="-98" y="-100" width="196" height="14" rx="4" fill="#101c38"/>
      {pose === "mud" && (
        <>
          <ellipse cx="-70" cy="-60" rx="20" ry="14" fill="#7a5230"/>
          <ellipse cx="38" cy="-30" rx="24" ry="15" fill="#7a5230"/>
          <ellipse cx="22" cy="-160" rx="14" ry="11" fill="#7a5230"/>
          <ellipse cx="-30" cy="-98" rx="12" ry="8" fill="#7a5230"/>
          <circle cx="-104" cy="-104" r="8" fill="#7a5230"/>
          <circle cx="100" cy="-124" r="10" fill="#7a5230"/>
          <circle cx="84" cy="-150" r="6" fill="#7a5230"/>
        </>
      )}
    </g>
  );
}

/** Dex. Portrait for chips, the starting grid and standings. Used in: Kart race, Boat race. */
export function FaceDex({ pose = "calm" }: { pose?: FacePose }) {
  return (
    <g>
      <path d="M-40 48Q-38 18 0 18Q38 18 40 48Z" fill="#c4b5fd" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
      <circle cx="0" cy="-8" r="34" fill="#6a3fd8" stroke="#101c38" strokeWidth="4"/>
      <path d="M-24 -8Q-24 -14 -18 -14H18Q24 -14 24 -8V4Q24 20 0 20Q-24 20 -24 4Z" fill="#d9a066" stroke="#101c38" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
      <g transform="translate(0 -28) scale(0.42)">
        <path d="M6 -24L-15 4H-2L-8 24L16 -6H3Z" fill="#fff"/>
      </g>
      {pose === "calm" && (
        <>
          <circle cx="-9" cy="-1" r="3.4" fill="#101c38"/>
          <circle cx="9" cy="-1" r="3.4" fill="#101c38"/>
          <path d="M-6 10H6" fill="none" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "win" && (
        <>
          <path d="M-13 0q4 -6 8 0M5 0q4 -6 8 0" fill="none" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-8 7H8Q7 15 0 15Q-7 15 -8 7Z" fill="#fff" stroke="#101c38" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "lose" && (
        <>
          <circle cx="-9" cy="0" r="3.4" fill="#101c38"/>
          <circle cx="9" cy="0" r="3.4" fill="#101c38"/>
          <path d="M-7 12q7 -6 14 0" fill="none" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-15 -6l8 -3M15 -6l-8 -3" fill="none" stroke="#101c38" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
    </g>
  );
}

/** Your boat. Empty seat. Put Ace at x 46, feet at y 60, about 60 tall. Used in: Boat race. */
export function Boat({ pose = "sail", c = "#1d4ed8" }: { pose?: BoatPose; c?: string }) {
  return (
    <g>
      {pose === "surge" && (
        <>
          <path d="M-84 60H-22M-66 72H-8M-88 84H-30" fill="none" stroke="#fff" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-8 86Q2 66 14 76Q8 88 -2 92Z" fill="#fff" stroke="#93c5fd" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {(pose === "sail" || pose === "surge") && (
        <>
          <path d="M74 6V60" fill="none" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M78 9C101 21 110 39 110 54H78Z" fill="#fff" stroke="#101c38" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M79 40C92 41 101 44 107 47" fill="none" stroke={c} strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "slow" && (
        <>
          <path d="M74 6V60" fill="none" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M78 12Q90 24 84 34Q96 44 88 54H78Z" fill="#fff" stroke="#101c38" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      <path d="M8 58H122C118 76 106 86 92 86H36C22 86 12 76 8 58Z" fill={c} stroke="#101c38" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M14 68H116" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
      {pose === "slow" && (
        <>
          <path d="M118 78q8 -14 12 -2q4 8 -4 10zM-2 80q-8 -10 -2 -14q10 2 8 12z" fill="#fff" stroke="#93c5fd" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      <path d="M4 90q11 -8 22 0t22 0t22 0t22 0t22 0t20 -2" fill="none" stroke="#dbeafe" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
    </g>
  );
}

/** Riley’s boat. Riley wears the same one-stripe helmet as in the kart. Used in: Boat race. */
export function BoatRiley({ pose = "sail", c = "#c2410c" }: { pose?: BoatPose; c?: string }) {
  return (
    <g>
      {pose === "surge" && (
        <>
          <path d="M-84 60H-22M-66 72H-8M-88 84H-30" fill="none" stroke="#fff" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-8 86Q2 66 14 76Q8 88 -2 92Z" fill="#fff" stroke="#93c5fd" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {(pose === "sail" || pose === "surge") && (
        <>
          <path d="M74 6V60" fill="none" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M78 9C101 21 110 39 110 54H78Z" fill="#fff" stroke="#101c38" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M79 40C92 41 101 44 107 47" fill="none" stroke={c} strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "slow" && (
        <>
          <path d="M74 6V60" fill="none" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M78 12Q90 24 84 34Q96 44 88 54H78Z" fill="#fff" stroke="#101c38" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      <path d="M28 60C28 46 62 46 62 60Z" fill="#fdba74" stroke="#101c38" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
      <circle cx="45" cy="34" r="17" fill="#c2410c" stroke="#101c38" strokeWidth="3.5"/>
      <path d="M48 26H59Q62 34 59 43Q52 46 46 43Q43 34 48 26Z" fill="#f3c9a0" stroke="#101c38" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
      <circle cx="54" cy="34" r="2.4" fill="#101c38"/>
      <path d="M52 40H57" fill="none" stroke="#101c38" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M29 30Q36 27 44 28" fill="none" stroke="#fff" strokeWidth="4.5" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M8 58H122C118 76 106 86 92 86H36C22 86 12 76 8 58Z" fill={c} stroke="#101c38" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M14 68H116" fill="none" stroke="#fff" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
      {pose === "slow" && (
        <>
          <path d="M118 78q8 -14 12 -2q4 8 -4 10zM-2 80q-8 -10 -2 -14q10 2 8 12z" fill="#fff" stroke="#93c5fd" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      <path d="M4 90q11 -8 22 0t22 0t22 0t22 0t22 0t20 -2" fill="none" stroke="#dbeafe" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
    </g>
  );
}

/** Your kart, from the seat. Ace stands on the dash pad at x −196, y 66. Never draw Ace from behind. Used in: Kart race. */
export function Cockpit({ turn = 0 }: { turn?: number }) {
  return (
    <g>
      <path d="M-330 130L-196 22Q-180 8 -150 4L-60 -14Q0 -26 60 -14L150 4Q180 8 196 22L330 130Z" fill="#2563eb" stroke="#101c38" strokeWidth="7" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M-34 -19L-74 130H74L34 -19Q0 -26 -34 -19Z" fill="#fff"/>
      <path d="M-18 -21L-40 130H40L18 -21Q0 -26 -18 -21Z" fill="#3478f6"/>
      <path d="M-420 160V130Q-400 74 -300 66L300 66Q400 74 420 130V160Z" fill="#101c38"/>
      <ellipse cx="-196" cy="66" rx="48" ry="12" fill="#26335a"/>
      <g transform={`translate(0 86) rotate(${turn}) scale(1 0.8)`}>
        <circle cx="0" cy="0" r="70" fill="none" stroke="#0b1429" strokeWidth="22"/>
        <circle cx="0" cy="0" r="70" fill="none" stroke="#475569" strokeWidth="7"/>
        <path d="M-62 4H62M0 4V64" fill="none" stroke="#334155" strokeWidth="18" strokeLinecap="round" strokeLinejoin="round"/>
        <circle cx="0" cy="2" r="22" fill="#3478f6" stroke="#0b1429" strokeWidth="6"/>
      </g>
    </g>
  );
}

/** Pencil tower. Fast, hits one enemy. Costs 40. Used in: Tower defense. */
export function TowerPencil({ pose = "idle", aim = 0 }: { pose?: TowerPose; aim?: number }) {
  return (
    <g>
      <rect x="-19" y="-18" width="38" height="28" rx="8" fill="#94a3b8" stroke="#101c38" strokeWidth="3.5"/>
      <g transform={`translate(0 -14) rotate(${aim})`}>
        <path d="M-24 -8H22V8H-24Z" fill="#fbbf24" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M22 -8L40 0L22 8Z" fill="#f6dcb4" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M34 -2.6L40 0L34 2.6Z" fill="#101c38"/>
        <rect x="-34" y="-8" width="11" height="16" rx="3" fill="#f472b6" stroke="#101c38" strokeWidth="3"/>
        <path d="M-20 0H20" fill="none" stroke="#d97706" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        {pose === "fire" && (
          <>
            <path d="M44 0L56 0M43 -6L52 -13M43 6L52 13" fill="none" stroke="#f59e0b" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"/>
          </>
        )}
      </g>
    </g>
  );
}

/** Compass tower. Hits everyone nearby. Costs 60. Used in: Tower defense. */
export function TowerCompass({ pose = "idle", aim = -60 }: { pose?: TowerPose; aim?: number }) {
  return (
    <g>
      {pose === "fire" && (
        <>
          <circle cx="0" cy="-30" r="29" fill="none" stroke="#60a5fa" strokeWidth="6" opacity="0.8"/>
        </>
      )}
      <path d="M-22 8L-14 -22H14L22 8Z" fill="#3478f6" stroke="#101c38" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M-17 -6H17" fill="none" stroke="#93c5fd" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
      <circle cx="0" cy="-30" r="16" fill="#dbeafe" stroke="#101c38" strokeWidth="3.5"/>
      <path d="M0 -42V-39M0 -21V-18M-12 -30H-9M9 -30H12" fill="none" stroke="#64748b" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
      <g transform={`translate(0 -30) rotate(${aim})`}>
        <path d="M0 -3.5L10 0L0 3.5Z" fill="#dc2626"/>
        <path d="M0 -3.5L-10 0L0 3.5Z" fill="#64748b"/>
      </g>
    </g>
  );
}

/** Eraser tower. Slows them down. Costs 50. Used in: Tower defense. */
export function TowerEraser({ pose = "idle", aim = 0 }: { pose?: TowerPose; aim?: number }) {
  return (
    <g>
      <rect x="-21" y="-12" width="42" height="22" rx="7" fill="#94a3b8" stroke="#101c38" strokeWidth="3.5"/>
      <g transform={`translate(0 -14) rotate(${aim})`}>
        <rect x="-18" y="-13" width="48" height="26" rx="8" fill="#f9a8d4" stroke="#101c38" strokeWidth="3.5"/>
        <rect x="-18" y="-13" width="19" height="26" rx="6" fill="#2563eb" stroke="#101c38" strokeWidth="3.5"/>
        <path d="M-9 -12V12" fill="none" stroke="#fff" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        {pose === "fire" && (
          <>
            <circle cx="39" cy="0" r="6" fill="#fbcfe8" stroke="#be3a83" strokeWidth="2"/>
            <circle cx="48" cy="-7" r="4" fill="#fbcfe8" stroke="#be3a83" strokeWidth="2"/>
            <circle cx="48" cy="8" r="3.5" fill="#fbcfe8" stroke="#be3a83" strokeWidth="2"/>
          </>
        )}
      </g>
    </g>
  );
}

/** Tower pad. Origin is the pad’s center. A tower sits 8 above it. Used in: Tower defense. */
export function TowerPad({ pose = "open" }: { pose?: PadPose }) {
  return (
    <g>
      <ellipse cx="0" cy="6" rx="38" ry="27" fill="#6b7a90"/>
      {pose === "open" && (
        <>
          <ellipse cx="0" cy="0" rx="38" ry="27" fill="#c3ccd9" stroke="#6b7a90" strokeWidth="3" strokeDasharray="7 6"/>
          <path d="M-10 0H10M0 -10V10" fill="none" stroke="#64748b" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "ready" && (
        <>
          <ellipse cx="0" cy="0" rx="38" ry="27" fill="#dbeafe" stroke="#1d4ed8" strokeWidth="3" strokeDasharray="7 6"/>
          <path d="M-10 0H10M0 -10V10" fill="none" stroke="#1d4ed8" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "taken" && (
        <>
          <ellipse cx="0" cy="0" rx="38" ry="27" fill="#c3ccd9" stroke="#6b7a90" strokeWidth="3"/>
        </>
      )}
    </g>
  );
}

/** The base. Ace stands at x −92, feet at y 92. Used in: Tower defense. */
export function Base({ pose = "ok" }: { pose?: BasePose }) {
  return (
    <g>
      <ellipse cx="0" cy="58" rx="76" ry="14" fill="#5fae73"/>
      {(pose === "ok" || pose === "hurt") && (
        <>
          <path d="M0 -62V-92" fill="none" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M1 -92L34 -82L1 -72Z" fill="#fbbf24" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "lost" && (
        <>
          <path d="M0 -62L16 -84" fill="none" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M16 -84L38 -66L22 -58Z" fill="#fbbf24" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      <rect x="-58" y="-18" width="116" height="74" rx="4" fill="#f1f5fb" stroke="#101c38" strokeWidth="4"/>
      <path d="M-70 -18L0 -62L70 -18Z" fill="#2563eb" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
      <rect x="-66" y="-30" width="26" height="86" rx="0" fill="#dbe6f6" stroke="#101c38" strokeWidth="4"/>
      <rect x="40" y="-30" width="26" height="86" rx="0" fill="#dbe6f6" stroke="#101c38" strokeWidth="4"/>
      <path d="M-72 -30L-53 -58L-34 -30ZM34 -30L53 -58L72 -30Z" fill="#3478f6" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M-15 56V22A15 15 0 0 1 15 22V56Z" fill="#101c38"/>
      <circle cx="0" cy="-32" r="9" fill="#fff" stroke="#101c38" strokeWidth="3"/>
      {(pose === "hurt" || pose === "lost") && (
        <>
          <path d="M-34 -8L-26 4L-34 14L-24 26M28 2L36 12L27 20" fill="none" stroke="#101c38" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round"/>
          <path d="M-58 -2H-48M50 20H62" fill="none" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
        </>
      )}
      {pose === "lost" && (
        <>
          <path d="M-44 -40Q-56 -56 -44 -66Q-40 -82 -26 -74Q-12 -78 -14 -62Q-6 -50 -20 -44Q-32 -34 -44 -40Z" fill="#64748b" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" opacity="0.85"/>
          <path d="M30 -54Q22 -68 34 -74Q40 -86 52 -78Q64 -76 60 -64Q62 -52 48 -50Q38 -46 30 -54Z" fill="#94a3b8" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" opacity="0.85"/>
        </>
      )}
    </g>
  );
}

/** Critical hit. Shown for 0.9 seconds. Reads −3. Used in: Tower defense. */
export function CritBurst() {
  return (
    <g>
      <path d="M0 -52L12 -20L46 -28L24 0L46 28L12 20L0 52L-12 20L-46 28L-24 0L-46 -28L-12 -20Z" fill="#fcd34d" stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M-16 1H-6M8 -9H17L11 -2Q18 -1 17 5Q15 11 6 9" fill="none" stroke="#101c38" strokeWidth="4.5" strokeLinecap="round" strokeLinejoin="round"/>
    </g>
  );
}

/** Tree. Used in: Tower defense, Kart race. */
export function Tree() {
  return (
    <g>
      <ellipse cx="0" cy="0" rx="34" ry="7" fill="#4f9b62"/>
      <rect x="-8" y="-48" width="16" height="50" rx="0" fill="#8a5a33"/>
      <circle cx="0" cy="-92" r="52" fill="#2f9e57"/>
      <circle cx="-16" cy="-108" r="26" fill="#4cb872"/>
    </g>
  );
}

/** Pine. Used in: Kart race. */
export function Pine() {
  return (
    <g>
      <ellipse cx="0" cy="0" rx="30" ry="6" fill="#4f9b62"/>
      <rect x="-6" y="-24" width="12" height="26" rx="0" fill="#7a4d2b"/>
      <path d="M0 -168L34 -96H18L48 -50H24L58 -16H-58L-24 -50H-48L-18 -96H-34Z" fill="#1f7a47"/>
      <path d="M0 -168L0 -16H-58L-24 -50H-48L-18 -96H-34Z" fill="#2b8f56"/>
    </g>
  );
}

/** Rock. Used in: Tower defense. */
export function Rock() {
  return (
    <g>
      <path d="M-20 4Q-22 -16 -4 -18Q18 -20 20 4Z" fill="#a7b2c2"/>
      <path d="M-20 4Q-22 -16 -4 -18Q-12 -6 -8 4Z" fill="#c3ccd9"/>
    </g>
  );
}

/** Flowers. Used in: Tower defense. */
export function Flowers() {
  return (
    <g>
      <circle cx="-9" cy="0" r="5" fill="#fff"/>
      <circle cx="-9" cy="0" r="2" fill="#fbbf24"/>
      <circle cx="7" cy="-6" r="5" fill="#fde68a"/>
      <circle cx="7" cy="-6" r="2" fill="#b45309"/>
      <circle cx="4" cy="7" r="5" fill="#fff"/>
      <circle cx="4" cy="7" r="2" fill="#fbbf24"/>
    </g>
  );
}

/** Pennant. Used in: Kart race. */
export function Pennant({ c = "#fbbf24" }: { c?: string }) {
  return (
    <g>
      <rect x="-4" y="-150" width="8" height="150" rx="0" fill="#334155"/>
      <path d="M4 -150H74L58 -124L74 -98H4Z" fill={c} stroke="#101c38" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round"/>
    </g>
  );
}

/** Tire stack. Used in: Kart race. */
export function Tires() {
  return (
    <g>
      <ellipse cx="-30" cy="-12" rx="28" ry="15" fill="#1f2937"/>
      <ellipse cx="-30" cy="-14" rx="11" ry="5" fill="#0f172a"/>
      <ellipse cx="30" cy="-12" rx="28" ry="15" fill="#1f2937"/>
      <ellipse cx="30" cy="-14" rx="11" ry="5" fill="#0f172a"/>
      <ellipse cx="0" cy="-32" rx="28" ry="15" fill="#334155"/>
      <ellipse cx="0" cy="-34" rx="11" ry="5" fill="#0f172a"/>
    </g>
  );
}

/** Finish arch. Straddles the whole road. 1200 wide is the road. Used in: Kart race. */
export function FinishArch() {
  return (
    <g>
      <path d="M-640 0V-560M640 0V-560" fill="none" stroke="#334155" strokeWidth="30" strokeLinecap="round" strokeLinejoin="round"/>
      <rect x="-660" y="-620" width="1320" height="170" rx="22" fill="#101c38"/>
      <text x="0" y="-498" textAnchor="middle" fontSize="120" fontWeight="800" fontFamily="Gabarito,sans-serif" fill="#fff" letterSpacing="14">FINISH</text>
    </g>
  );
}

/** Finish buoy. Used in: Boat race. */
export function Buoy() {
  return (
    <g>
      <ellipse cx="22" cy="57" rx="20" ry="6" fill="#5d97ea"/>
      <path d="M22 6V34" fill="none" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M22 6L40 13L22 20Z" fill="#dc2626" stroke="#101c38" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M10 34H34L38 54Q22 60 6 54Z" fill="#f97316" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M9 44H35" fill="none" stroke="#fff" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"/>
    </g>
  );
}

/** Coin. Used in: Obby. */
export function Coin() {
  return (
    <g>
      <circle cx="0" cy="0" r="12" fill="#fbbf24" stroke="#b45309" strokeWidth="3.5"/>
      <path d="M0 -5V5" fill="none" stroke="#b45309" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
    </g>
  );
}

/** Grass block. Origin is the top left corner. Set the width with w. Used in: Obby. */
export function PlatformGrass({ w = 160 }: { w?: number }) {
  return (
    <g>
      <rect x="0" y="0" width={w} height="90" rx="10" fill="#15803d"/>
      <rect x="0" y="0" width={w} height="16" rx="8" fill="#4ade80"/>
    </g>
  );
}

/** Blue platform. Origin is the top left corner. Set the width with w. Used in: Obby. */
export function PlatformBlue({ w = 160 }: { w?: number }) {
  return (
    <g>
      <rect x="0" y="0" width={w} height="30" rx="10" fill="#1b46a8"/>
      <rect x="0" y="0" width={w} height="16" rx="8" fill="#3478f6"/>
    </g>
  );
}

/** Gold platform. Origin is the top left corner. Set the width with w. Used in: Obby. */
export function PlatformGold({ w = 160 }: { w?: number }) {
  return (
    <g>
      <rect x="0" y="0" width={w} height="30" rx="10" fill="#b45309"/>
      <rect x="0" y="0" width={w} height="16" rx="8" fill="#fbbf24"/>
    </g>
  );
}

/** Lap flag. Used in: Obby. */
export function GoalFlag() {
  return (
    <g>
      <path d="M0 0V-150" fill="none" stroke="#101c38" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
      <path d="M3 -148L60 -128L3 -108Z" fill="#dc2626" stroke="#101c38" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
    </g>
  );
}

/** `box` is the viewBox that fits every pose. `poses` is [] when there is only one. `ground` is the y of the feet or base. */
export const SPRITES = {
  "flip": { Draw: Flip, title: "Flip", group: "Trap crew", box: [-56, -70, 112, 114], poses: ["walk", "rush", "hurt", "slowed", "beaten"], ground: 31 },
  "halfsy": { Draw: Halfsy, title: "Halfsy", group: "Trap crew", box: [-56, -70, 112, 114], poses: ["walk", "rush", "hurt", "slowed", "beaten"], ground: 31 },
  "wobble": { Draw: Wobble, title: "Wobble", group: "Trap crew", box: [-56, -70, 112, 114], poses: ["walk", "rush", "hurt", "slowed", "beaten"], ground: 31 },
  "sign-snatcher": { Draw: SignSnatcher, title: "The Sign Snatcher", group: "Boss", box: [0, 12, 240, 216], poses: ["idle", "gloat", "hurt", "beaten", "final"], ground: 214 },
  "kart-riley": { Draw: KartRiley, title: "Riley’s kart", group: "Racers", box: [-130, -200, 260, 218], poses: ["drive", "boost", "mud"], ground: 0 },
  "face-riley": { Draw: FaceRiley, title: "Riley", group: "Racers", box: [-48, -50, 96, 100], poses: ["calm", "win", "lose"], ground: 48 },
  "kart-nova": { Draw: KartNova, title: "Nova’s kart", group: "Racers", box: [-130, -200, 260, 218], poses: ["drive", "boost", "mud"], ground: 0 },
  "face-nova": { Draw: FaceNova, title: "Nova", group: "Racers", box: [-48, -50, 96, 100], poses: ["calm", "win", "lose"], ground: 48 },
  "kart-dex": { Draw: KartDex, title: "Dex’s kart", group: "Racers", box: [-130, -200, 260, 218], poses: ["drive", "boost", "mud"], ground: 0 },
  "face-dex": { Draw: FaceDex, title: "Dex", group: "Racers", box: [-48, -50, 96, 100], poses: ["calm", "win", "lose"], ground: 48 },
  "boat": { Draw: Boat, title: "Your boat", group: "Racers", box: [-92, 0, 228, 98], poses: ["sail", "surge", "slow"], ground: 88 },
  "boat-riley": { Draw: BoatRiley, title: "Riley’s boat", group: "Racers", box: [-92, 0, 228, 98], poses: ["sail", "surge", "slow"], ground: 88 },
  "cockpit": { Draw: Cockpit, title: "Your kart, from the seat", group: "Racers", box: [-430, -32, 860, 190], poses: [], ground: 0 },
  "tower-pencil": { Draw: TowerPencil, title: "Pencil tower", group: "Towers", box: [-54, -70, 108, 94], poses: ["idle", "fire"], ground: 10 },
  "tower-compass": { Draw: TowerCompass, title: "Compass tower", group: "Towers", box: [-54, -70, 108, 94], poses: ["idle", "fire"], ground: 10 },
  "tower-eraser": { Draw: TowerEraser, title: "Eraser tower", group: "Towers", box: [-54, -70, 108, 94], poses: ["idle", "fire"], ground: 10 },
  "tower-pad": { Draw: TowerPad, title: "Tower pad", group: "Towers", box: [-44, -32, 88, 70], poses: ["open", "ready", "taken"], ground: 0 },
  "base": { Draw: Base, title: "The base", group: "Towers", box: [-84, -104, 168, 180], poses: ["ok", "hurt", "lost"], ground: 58 },
  "crit": { Draw: CritBurst, title: "Critical hit", group: "Effects", box: [-56, -60, 112, 120], poses: [], ground: 0 },
  "tree": { Draw: Tree, title: "Tree", group: "World", box: [-62, -152, 124, 162], poses: [], ground: 0 },
  "pine": { Draw: Pine, title: "Pine", group: "World", box: [-64, -174, 128, 184], poses: [], ground: 0 },
  "rock": { Draw: Rock, title: "Rock", group: "World", box: [-26, -24, 52, 32], poses: [], ground: 0 },
  "flowers": { Draw: Flowers, title: "Flowers", group: "World", box: [-20, -16, 40, 34], poses: [], ground: 0 },
  "pennant": { Draw: Pennant, title: "Pennant", group: "World", box: [-12, -160, 96, 168], poses: [], ground: 0 },
  "tires": { Draw: Tires, title: "Tire stack", group: "World", box: [-64, -54, 128, 62], poses: [], ground: 0 },
  "finish-arch": { Draw: FinishArch, title: "Finish arch", group: "World", box: [-680, -640, 1360, 660], poses: [], ground: 0 },
  "buoy": { Draw: Buoy, title: "Finish buoy", group: "World", box: [0, 0, 44, 66], poses: [], ground: 57 },
  "coin": { Draw: Coin, title: "Coin", group: "World", box: [-16, -16, 32, 32], poses: [], ground: 0 },
  "platform-grass": { Draw: PlatformGrass, title: "Grass block", group: "World", box: [-6, -6, 172, 102], poses: [], ground: 0 },
  "platform-blue": { Draw: PlatformBlue, title: "Blue platform", group: "World", box: [-6, -6, 172, 42], poses: [], ground: 0 },
  "platform-gold": { Draw: PlatformGold, title: "Gold platform", group: "World", box: [-6, -6, 172, 42], poses: [], ground: 0 },
  "goal-flag": { Draw: GoalFlag, title: "Lap flag", group: "World", box: [-10, -160, 80, 168], poses: [], ground: 0 },
} as const;
export type SpriteName = keyof typeof SPRITES;

type SpriteProps<T extends SpriteName> = {
  name: T;
  className?: string;
  style?: CSSProperties;
  /** What a screen reader says. Leave it out when the name is already in the text next to it. */
  label?: string;
  /** Crop to part of the art, as a viewBox string. */
  box?: string;
} & ComponentProps<(typeof SPRITES)[T]["Draw"]>;

export function Sprite<T extends SpriteName>({ name, className = "", style, label, box, ...rest }: SpriteProps<T>) {
  const s = SPRITES[name];
  const Draw = s.Draw as unknown as ComponentType<Record<string, unknown>>;
  return (
    <svg viewBox={box ?? s.box.join(" ")} role={label ? "img" : undefined} aria-label={label} aria-hidden={label ? undefined : true} className={`block ${className}`} style={style}>
      <Draw {...rest} />
    </svg>
  );
}
