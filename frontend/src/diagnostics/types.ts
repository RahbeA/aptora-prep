export type Table = { caption: string; headers: string[]; rows: (string | number)[][] };

export type DiagnosticQuestion = {
  /** Broad skill area, used for the results breakdown. */
  skill: string;
  /** Specific topic, shown above the question. */
  topic: string;
  prompt: string;
  options: string[];
  answer: number;
  explain: string;
  /** Key into the diagnostic's passages. */
  passage?: string;
  table?: Table;
  /** Math only: the option Ace picks. */
  ace?: number;
};

export type Diagnostic = {
  /** URL slug: /diagnostics/<slug> */
  slug: string;
  /** Stored in the database as source_content. */
  sourceKey: string;
  subject: string;
  title: string;
  tagline: string;
  blurb: string;
  minutes: number;
  /** Shown on the intro screen. */
  rules: string[];
  questions: DiagnosticQuestion[];
  passages?: Record<string, { title: string; text: string[] }>;
  /** "Beat Ace" mode: Ace answers every question too. */
  versusAce?: boolean;
};
