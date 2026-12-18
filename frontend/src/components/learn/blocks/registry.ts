/**
 * Lesson step kinds: the one place a step kind is registered in the app. Lesson.tsx plays steps through
 * this map and the admin content editor edits and previews them through it. The server side lives in
 * backend/learning/blocks.py; docs/course-system.md describes every kind's JSON.
 */
import { cards } from "./cards";
import { cheatsheet } from "./cheatsheet";
import { desmos } from "./desmos";
import { check } from "./check";
import { idea } from "./idea";
import { mastery } from "./mastery";
import { sim } from "./sim";
import { trap } from "./trap";
import { tryBlock } from "./try";
import type { BlockDef } from "./types";
import { video } from "./video";
import { worked } from "./worked";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export const BLOCKS: Record<string, BlockDef<any>> = {
  [idea.kind]: idea,
  [worked.kind]: worked,
  [tryBlock.kind]: tryBlock,
  [check.kind]: check,
  [video.kind]: video,
  [trap.kind]: trap,
  [cheatsheet.kind]: cheatsheet,
  [cards.kind]: cards,
  [mastery.kind]: mastery,
  [sim.kind]: sim,
  [desmos.kind]: desmos,
};

export const blockFor = (kind: unknown) => (typeof kind === "string" ? BLOCKS[kind] : undefined);
export type { BlockDef, Data, EditorProps, Footer, FooterAction, PlayerProps, PreviewProps } from "./types";
