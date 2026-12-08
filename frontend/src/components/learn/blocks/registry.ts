/**
 * Lesson step kinds: the one place a step kind is registered in the app. Lesson.tsx plays steps through
 * this map and the admin content editor edits and previews them through it. The server side lives in
 * backend/learning/blocks.py; docs/course-system.md describes every kind's JSON.
 */
import { check } from "./check";
import { idea } from "./idea";
import { tryBlock } from "./try";
import type { BlockDef } from "./types";
import { worked } from "./worked";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export const BLOCKS: Record<string, BlockDef<any>> = {
  [idea.kind]: idea,
  [worked.kind]: worked,
  [tryBlock.kind]: tryBlock,
  [check.kind]: check,
};

export const blockFor = (kind: unknown) => (typeof kind === "string" ? BLOCKS[kind] : undefined);
export type { BlockDef, Data, EditorProps, Footer, FooterAction, PlayerProps, PreviewProps } from "./types";
