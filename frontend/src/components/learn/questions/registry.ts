/**
 * Question kinds: the one place a kind is registered in the app. Lesson checks, practice, mistake review,
 * mastery checks and the admin preview all draw questions through this map. Grading lives on the server
 * (backend/learning/graders.py); docs/course-system.md describes each kind's data and response.
 */
import { graph } from "./graph";
import { highlight } from "./highlight";
import { match } from "./match";
import { mcq } from "./mcq";
import { order } from "./order";
import { spotMistake } from "./spot";
import { spr } from "./spr";
import { tapFix } from "./tapfix";
import type { KindDef } from "./types";

export const KINDS: Record<string, KindDef> = Object.fromEntries(
  [mcq, spr, spotMistake, highlight, tapFix, order, graph, match].map((k) => [k.kind, k]),
);

/** The kind's definition, falling back to multiple choice for anything this version doesn't know. */
export const kindFor = (kind: string | undefined): KindDef => KINDS[kind ?? ""] ?? (kind === "spr" ? spr : mcq);
