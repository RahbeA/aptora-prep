/** Shared shapes for the arcade games. */
/** `skill` is the course-map skill the item tests (see skills.ts); untagged items aren't reported. `choices` overrides
 * the option count when the pick isn't between `options` (Trap Hunter picks one of four traps). */
export type Question = { text: string; options: string[]; answer: number; why: string; skill?: string; choices?: number };

/** 0 = Flip (lost sign), 1 = Halfsy (distributed to one term), 2 = Wobble (divided part of a side). */
export type Trap = 0 | 1 | 2;
/** `trapOption` is the index of the wrong option a student lands on when they fall for `trap`. */
export type TrapQuestion = Question & { trap: Trap; trapOption: number };

export type Missed = { text: string; answer: string; why: string };

import type { SkillResult } from "./skills";

/** What a game hands back when it ends. The first four fields match progressApi.round(). */
export type GameResult = {
  score: number;
  correct: number;
  answered: number;
  bestStreak: number;
  won: boolean;
  /** Real play time, for study minutes. */
  seconds: number;
  missed: Missed[];
  /** Per-skill results for the knowledge model. */
  results: SkillResult[];
};

export type GameProps = {
  /** Called once when the game ends. Save the round here. */
  onFinish?: (result: GameResult) => void;
  /** The X in the header. */
  onExit?: () => void;
  /** XP from the server. The finish screen hides the XP tile until this is a number. */
  xp?: number | null;
};
