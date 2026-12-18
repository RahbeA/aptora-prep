import {
  ArrowLeft, Brain, Calculator, Camera, Check, CircleDot, Cloud, Copy, Crown, Flame, FlameKindling, FlaskConical,
  Mail, MessageCircle, Minus, PenLine, Plane, Rocket, Satellite, Share2, TimerOff, Trophy, UserPlus, X, Zap,
} from "lucide-react";
import type { IconName } from "./data";

const ICONS = {
  cloud: Cloud, brain: Brain, zap: Zap, plane: Plane, rocket: Rocket, crown: Crown, calculator: Calculator,
  "pen-line": PenLine, "flask-conical": FlaskConical, x: X, trophy: Trophy, flame: Flame,
  "flame-kindling": FlameKindling, minus: Minus, "timer-off": TimerOff, copy: Copy, "arrow-left": ArrowLeft,
  check: Check, "share-2": Share2, "user-plus": UserPlus, "message-circle": MessageCircle, camera: Camera,
  mail: Mail, "circle-dot": CircleDot, satellite: Satellite,
} as const;

/** The design's lucide icons, always decorative: every tier also has a name. */
export function Icon({ i, size = 18 }: { i: IconName; size?: number }) {
  const C = ICONS[i];
  return <C size={size} strokeWidth={2} aria-hidden="true" />;
}
