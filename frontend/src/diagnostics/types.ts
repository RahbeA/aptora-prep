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
  /** Beat Ace only: the option Ace picks. */
  ace?: number;
  /** Beat Ace only: what Ace mutters while he works. Must not give his answer away. */
  aceThoughts?: string[];
  /** Beat Ace only: Ace's working, shown once his answer is revealed. */
  aceWork?: string;
  /** Beat Ace only: how long Ace takes to lock in, in ms. Fast on the traps he falls for. */
  aceMs?: number;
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
