import { useCallback, useEffect, useState } from "react";
import { api, ApiError } from "./api";
import type { MasteryLevel } from "../components/ds/meters";
import type { Table } from "./learning";
import type { Confidence, PQuestion, QResponse, Reveal } from "./practice";

export type ChapterStatus = "mastered" | "current" | "in_progress" | "not_started" | "locked";
export type SkillStatus = "m" | "p" | "f" | "n" | "l";
export type LessonState = "done" | "in_progress" | "not_started";

export type CourseRef = { slug: string; title: string; exam_label?: string };
export type CourseListItem = { slug: string; title: string; exam: "sat" | "act"; exam_label: string; icon: string; pct: number; primary: boolean };
export type CourseIndex = { courses: CourseListItem[]; default: string; primary_exam: "sat" | "act"; groups: Record<string, string> };

export type ChapterRow = {
  slug: string;
  n: string;
  name: string;
  objective: string;
  status: ChapterStatus;
  level: MasteryLevel;
  locked: boolean;
  lessons: number;
  lessons_done: number;
  lesson_index: number | null;
  target: string | null;
  target_started: boolean;
  skills: number;
  skills_mastered: number;
  mastered_on: string | null;
  pct: number;
};

export type NextUp = {
  lesson: string;
  title: string;
  minutes: number;
  minutes_left: number;
  resume: boolean;
  step: number;
  steps: number;
  chapter: string;
  chapter_name: string;
  chapter_n: string;
  unit: string;
  unit_name: string;
  unit_n: number;
  course: string;
  course_title: string;
  exam_label: string;
  skill: string;
  objective: string;
};

export type DiagnosticRef = { id: number; date: string; score: number | null; domains: Record<string, [number, number]> } | null;

export type Course = {
  slug: string;
  title: string;
  exam: "sat" | "act";
  exam_label: string;
  icon: string;
  description: string;
  pct: number;
  counts: { skills: number; mastered: number; in_progress: number; not_started: number };
  mastered_pct: number;
  learning_pct: number;
  chapters: number;
  chapters_mastered: number;
  lessons_total: number;
  lessons_done: number;
  minutes_left: number;
  units: { slug: string; n: number; name: string; weight: number | null; description: string; pct: number; current: boolean; chapters: ChapterRow[] }[];
  next: NextUp | null;
  diagnostic: DiagnosticRef;
};

export type SkillRef = { slug: string; name: string; level: MasteryLevel };

export type Unit = {
  course: CourseRef;
  slug: string;
  /** Course-map unit id (e.g. BOTH-MATH-U01), or null for a unit not on the course map. */
  code: string | null;
  n: number;
  name: string;
  weight: number | null;
  description: string;
  pct: number;
  mastered_pct: number;
  learning_pct: number;
  skills: number;
  skills_mastered: number;
  lessons_total: number;
  lessons_done: number;
  chapters: ChapterRow[];
  objectives: { text: string; level: MasteryLevel }[];
  prerequisites: (SkillRef & { course: string })[];
  diagnostic: { id: number; date: string; result: [number, number] } | null;
};

export type ChapterLesson = { slug: string; title: string; minutes: number; status: LessonState; step: number; steps: number; bookmarked: boolean };
export type Chapter = {
  course: CourseRef;
  unit: { slug: string; n: number; name: string };
  slug: string;
  n: string;
  name: string;
  objective: string;
  description: string;
  objectives: string[];
  locked: boolean;
  level: MasteryLevel;
  pct: number;
  lessons: ChapterLesson[];
  skills: (SkillRef & { status: SkillStatus })[];
  prerequisites: (SkillRef & { blocking: boolean })[];
  unlocks: { slug: string; name: string }[];
  prev: { slug: string; name: string } | null;
  next: { slug: string; name: string } | null;
};

// ---- Lesson steps (see backend learning/content/lessons.py) ----
export type Box = { lines?: string[]; pending?: string[]; pending_result?: string; quote?: string; table?: Table; text?: string };
export type IdeaStep = { kind: "idea"; label: string; title: string; body: string[]; example?: Box; aside?: string; after?: string[] };
export type WorkedStep = { kind: "worked"; label: string; title: string; setup: Box; steps: { t: string; m: string }[] };
export type TryChoice = { label: string; feedback: string; correct: boolean; lines?: string[]; result?: string };
export type TryStep = { kind: "try"; label: string; title: string; setup?: Box; prompt?: string; choices: TryChoice[] };
/** A knowledge check's question: the same shape practice uses, so one player shows both. */
export type CheckQuestion = PQuestion;
export type CheckStep = { kind: "check"; label: string; question: CheckQuestion };
export type VideoStep = {
  kind: "video"; label: string; title: string; provider: "youtube" | "cloudflare" | "mux"; video_id: string; minutes: number;
  chapters?: { t: number; label: string }[]; captions_url?: string; steps?: string[];
  /** Practice after the video, in the public shape. Graded with `courses.check(..., item)`. */
  questions: PQuestion[]; watched: boolean;
};
export type TrapLine = { m: string; note?: string };
export type TrapStep = {
  kind: "trap"; label: string; title: string; code: string; trap_text: string; body: string;
  wrong?: TrapLine[]; right?: TrapLine[]; bad?: number; fix: (string | { t: string; d?: string })[]; questions: PQuestion[];
};
export type SheetItem = string | (Box & { t?: string; d?: string; ex?: string | Box });
export type SheetSection = { heading?: string; items: SheetItem[] };
export type CheatsheetStep = { kind: "cheatsheet"; label: string; title: string; sections: SheetSection[] };
export type CardsStep = { kind: "cards"; label: string; title?: string; deck: string; deck_name: string; count: number };
export type MasteryStep = {
  kind: "mastery"; label: string; title: string; skills: string[]; skill_names: string[]; count: number; pass_pct: number; need: number;
  last: { session: number; right: number; total: number; passed: boolean } | null;
};
/** A simulator. `config` is checked per engine on the server (learning/sims.py); goals never gate. */
export type SimStep = { kind: "sim"; label: string; title: string; engine: string; prompt?: string; config: Record<string, unknown> };
/** A guided Desmos activity (learning/blocks.py `_desmos`). Never gates. */
export type DesmosStep = {
  kind: "desmos"; label: string; title: string; prompt: string;
  expressions?: { latex: string }[]; viewport?: { xmin: number; xmax: number; ymin: number; ymax: number };
  steps: string[];
  check: { type: "point"; answer: [number, number]; tol?: number } | { type: "value"; answer: number; tol?: number } | { type: "expression"; answer: string; tol?: number };
  when_faster?: string;
};
export type LessonStep = IdeaStep | WorkedStep | TryStep | CheckStep | VideoStep | TrapStep | CheatsheetStep | CardsStep | MasteryStep | SimStep | DesmosStep;
export type UnitCheatsheet = {
  unit: { slug: string; name: string }; course: { slug: string; title: string };
  sheets: { lesson: string; lesson_title: string; title: string; sections: SheetSection[] }[];
};

export type Lesson = {
  slug: string;
  title: string;
  minutes: number;
  xp: number;
  math: boolean; // shows the Desmos calculator
  course: CourseRef;
  unit: { slug: string; name: string };
  chapter: { slug: string; n: string; name: string };
  steps: LessonStep[];
  outline: { slug: string; title: string; status: LessonState }[];
  skills: SkillRef[];
  locked: boolean;
  blocking: SkillRef[];
  progress: { step: number; passed: number[]; completed: boolean; bookmarked: boolean; notes: string };
  next: { slug: string; title: string; minutes: number } | null;
};
/** The full reveal, after the first attempt. `first` is whether this attempt was the one that counted;
 *  `passed` lists every gating step passed so far. */
export type CheckResult = Reveal & { correct: boolean; first: boolean; feedback: string; passed: number[] };
export type Completion = { xp: number; minutes: number; skills: { slug: string; name: string; from: string; to: string }[] };

export type MapNode = {
  slug: string;
  name: string;
  unit: string;
  description: string;
  level: MasteryLevel;
  status: SkillStatus;
  current: boolean;
  pct: number;
  row: number;
  lane: number;
  requires: string[];
  unlocks: string[];
  lesson: string | null;
};
export type SkillMap = {
  course: CourseRef;
  courses: CourseListItem[];
  nodes: MapNode[];
  edges: { from: string; to: string }[];
  rows: number;
  counts: { mastered: number; learning: number; not_started: number; locked: number };
  selected: string | null;
};

export type SkillDetail = {
  slug: string;
  name: string;
  description: string;
  objectives: string[];
  course: CourseRef;
  unit: string;
  chapter: string | null;
  level: MasteryLevel;
  status: SkillStatus;
  locked: boolean;
  pct: number;
  next_level: string | null;
  requirements: { label: string; done: boolean; progress?: string }[];
  performance: { attempts: number; correct: number; recent: boolean[]; by_difficulty: Record<"easy" | "medium" | "hard", [number, number]> };
  questions: { prompt: string; difficulty: "easy" | "medium" | "hard"; correct: boolean; source: string }[];
  lessons: { slug: string; title: string; minutes: number; status: LessonState }[];
  next_steps: { label: string; to: string }[];
  prerequisites: SkillRef[];
  unlocks: SkillRef[];
};

const L = "learning";
const inCourse = (course?: string | null) => (course && course !== "map" ? `?course=${encodeURIComponent(course)}` : "");

export const courses = {
  index: () => api<CourseIndex>(`${L}/courses/`),
  course: (slug: string) => api<Course>(`${L}/courses/${slug}/`),
  // `course`: the course the page was opened from. A unit shared by the ACT and SAT courses links back to that one.
  unit: (slug: string, course?: string) => api<Unit>(`${L}/units/${slug}/${inCourse(course)}`),
  chapter: (slug: string, course?: string) => api<Chapter>(`${L}/chapters/${slug}/${inCourse(course)}`),
  lesson: (slug: string) => api<Lesson>(`${L}/lessons/${slug}/`),
  progress: (slug: string, data: { step?: number; elapsed?: number; bookmarked?: boolean; notes?: string; watched?: number }) =>
    api<{ ok: true; step: number; bookmarked: boolean }>(`${L}/lessons/${slug}/progress/`, data),
  check: (slug: string, step: number, response: QResponse, confidence?: Confidence | null, item?: number) =>
    api<CheckResult>(`${L}/lessons/${slug}/check/`, { step, response, ...(confidence ? { confidence } : {}), ...(item !== undefined ? { item } : {}) }),
  unitCheatsheet: (slug: string) => api<UnitCheatsheet>(`${L}/units/${slug}/cheatsheet/`),
  complete: (slug: string) => api<Completion>(`${L}/lessons/${slug}/complete/`, {}),
  skillMap: (course?: string) => api<SkillMap>(`${L}/skills/${course ? `?course=${encodeURIComponent(course)}` : ""}`),
  skill: (slug: string) => api<SkillDetail>(`${L}/skills/${slug}/`),
};

/** Load once per key; `reload` refetches. `notFound` is true on a 404. */
export function useLoad<T>(key: string | null, load: () => Promise<T>) {
  const [state, setState] = useState<{ key: string | null; data: T | null; error: boolean; notFound: boolean }>({ key: null, data: null, error: false, notFound: false });
  const [nonce, setNonce] = useState(0);
  useEffect(() => {
    if (!key) return;
    let live = true;
    load()
      .then((data) => live && setState({ key, data, error: false, notFound: false }))
      .catch((e) => live && setState({ key, data: null, error: true, notFound: e instanceof ApiError && e.status === 404 }));
    return () => {
      live = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, nonce]);
  const reload = useCallback(() => setNonce((n) => n + 1), []);
  const fresh = state.key === key;
  return { data: fresh ? state.data : null, error: fresh && state.error, notFound: fresh && state.notFound, reload };
}

export const levelName = (l: number) => ["Not started", "Familiar", "Proficient", "Mastered"][l] ?? "Not started";
