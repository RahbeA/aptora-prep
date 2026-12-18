/**
 * Per-skill game results for the knowledge model (Lane 6, POST /api/knowledge/events/).
 * Every skill a game reports must be in that game's `skill_ids` in content/course-map/interactives.csv,
 * or the server rejects the whole round. skills.test.ts checks this against the CSV. Sending is in report.ts.
 */
export const SKILL = {
  linearSolve: "BOTH-MATH-U01-S01", // Solving linear equations in one variable
  linearSpecial: "BOTH-MATH-U01-S02", // No solution or infinitely many solutions
  systems: "BOTH-MATH-U03-S01", // Solving a system of two linear equations
  distribute: "BOTH-MATH-U04-S01", // Combining like terms and distributing
  percents: "BOTH-MATH-U07-S04", // Percents
  percentChange: "BOTH-MATH-U07-S05", // Percent change
  transitions: "BOTH-ENG-U01-S01", // Choosing a transition by its logical relationship
  splices: "BOTH-ENG-U02-S02", // Run-ons and comma splices
  semicolons: "BOTH-ENG-U02-S03", // Semicolons between independent clauses
  commaConjunction: "BOTH-ENG-U02-S05", // Commas with coordinating conjunctions
  conjunctiveAdverbs: "BOTH-ENG-U02-S06", // Conjunctive adverbs and their punctuation
  subordination: "BOTH-ENG-U02-S07", // Subordination and coordination
  nonessential: "BOTH-ENG-U03-S03", // Commas around nonessential elements and appositives
  wordsInContext: "BOTH-READ-U02-S01", // Word and phrase meaning in context
} as const;

export const SKILL_UNIT = (skill: string) => skill.replace(/-S\d+$/, "");

/** The linear-equation trap codes used by Beat Ace and Trap Hunter (TrapCode in quick.ts). */
type LinearTrap = "sign_error" | "distribution_error" | "partial_division" | "wrong_quantity";

/** A number or a minus sign (ASCII - or Unicode −) multiplying a bracketed sum or difference, as in 2(x + 4) or −(x − 3). */
// A number or minus sign, an optional × or ·, then brackets holding a letter and a + or minus (hyphen, Unicode minus or en dash).
const DISTRIBUTES = /(\d|[-−–])\s*[×·]?\s*\([^()]*[a-z][^()]*[+\-−–][^()]*\)|(\d|[-−–])\s*[×·]?\s*\([^()]*[+\-−–][^()]*[a-z][^()]*\)/i;

/**
 * Tagging rule for the linear-equation games, decided by the item alone so the same equation gets the same skill
 * in every game: a no-solution question is its own skill; an equation that needs distributing is about
 * distributing; anything else is "solving a linear equation". `trap` only adds a distribution tag the text can't show.
 */
export function linearSkill(text: string, trap?: LinearTrap): string {
  if (/no solution|infinitely many/i.test(text)) return SKILL.linearSpecial;
  if (trap === "distribution_error" || DISTRIBUTES.test(text)) return SKILL.distribute;
  return SKILL.linearSolve;
}

/** Comma Splice Sprint bank (backend/learning/content/game_items.py SPLICES), tagged by what each item tests. */
const SPLICE_SKILLS: Record<string, string> = {
  "cs-01": SKILL.splices, "cs-02": SKILL.semicolons, "cs-03": SKILL.commaConjunction, "cs-04": SKILL.splices,
  "cs-05": SKILL.subordination, "cs-06": SKILL.conjunctiveAdverbs, "cs-07": SKILL.nonessential, "cs-08": SKILL.splices,
  "cs-09": SKILL.splices, "cs-10": SKILL.commaConjunction, "cs-11": SKILL.splices, "cs-12": SKILL.subordination,
  "cs-13": SKILL.commaConjunction, "cs-14": SKILL.splices, "cs-15": SKILL.nonessential, "cs-16": SKILL.splices,
  "cs-17": SKILL.semicolons, "cs-18": SKILL.splices, "cs-19": SKILL.subordination, "cs-20": SKILL.commaConjunction,
  "cs-21": SKILL.splices, "cs-22": SKILL.conjunctiveAdverbs, "cs-23": SKILL.nonessential, "cs-24": SKILL.splices,
};

/**
 * Skill for an item from a server bank, by game and item key. Undefined means "don't report it": a new bank
 * item needs a tag here (or, better, a skill field from the server) before it counts.
 */
export function bankSkill(slug: string, key: string): string | undefined {
  if (slug === "transition-match") return SKILL.transitions;
  if (slug === "context-clues") return SKILL.wordsInContext;
  if (slug === "comma-splice-sprint") return SPLICE_SKILLS[key.slice(0, 5)];
  return undefined;
}

/** One answered item. `choices` is how many options were on screen (0 = typed); the model discounts guessing. */
export type SkillResult = { skill: string; correct: boolean; seconds: number; choices: number };

export const MAX_RESULTS = 60; // MAX_RESULTS_PER_ROUND in backend/knowledge/services.py

/** Times answers within a round, so each result carries the seconds spent on that item. */
export class SkillLog {
  results: SkillResult[] = [];
  private last = Date.now();
  add(skill: string | undefined, correct: boolean, choices: number) {
    const now = Date.now();
    const seconds = Math.max(0, Math.round((now - this.last) / 100) / 10);
    this.last = now;
    if (skill && this.results.length < MAX_RESULTS) this.results.push({ skill, correct, seconds, choices: Math.max(2, Math.min(6, choices)) });
  }
}
