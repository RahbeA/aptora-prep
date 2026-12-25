import type { ComponentType } from "react";
import type { Lesson } from "../../../lib/courses";
import type { Lists } from "../../../lib/ops";

/** A step as stored: plain JSON. Editors and previews work on this loose shape. */
export type Data = Record<string, unknown>;

/** What the lesson player gives every step. `state` is this step's own scratch state (kept while the
 *  student moves between steps); `onPassed` tells the player a gating step was passed. */
export type PlayerProps<S> = {
  step: S;
  index: number;
  lesson: Lesson;
  state: unknown;
  setState: (v: unknown) => void;
  passed: boolean;
  onPassed: () => void;
  /** Move to the next step. Missing on the last step, where the lesson's own Finish button takes over. */
  next?: () => void;
};
/** A button in the lesson footer. */
export type FooterAction = { label: string; onClick: () => void; disabled?: boolean; busy?: boolean };
/** What a step wants in the lesson footer. A missing primary keeps the lesson's own Next / Finish. */
export type Footer = { primary?: FooterAction; secondary?: FooterAction & { icon?: "retry" } };

export type EditorProps = { st: Data; upd: (p: Data) => void; lists: Lists };
export type PreviewProps = { st: Data; lists: Lists };

/** One lesson step kind. Register it in registry.ts and in backend/learning/blocks.py. */
export type BlockDef<S> = {
  kind: string;
  name: string; // shown in the admin "Add step" menu
  titled: boolean; // has a title field
  gates: boolean; // the student must pass it before continuing
  template: Data; // a new, empty step
  Player: ComponentType<PlayerProps<S>>;
  /** Optional: buttons this step puts in the lesson footer (e.g. a check's Submit and Retry). */
  footer?: (props: PlayerProps<S>) => Footer | null;
  Editor: ComponentType<EditorProps>;
  Preview: ComponentType<PreviewProps>;
};
