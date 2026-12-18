/** Copy for the SAT and ACT overview pages (/sat, /act). */
export type ExamKey = "sat" | "act";

export type ExamContent = {
  name: string;
  title: string;
  lead: string;
  cta: string;
  facts: { k: string; v: string }[];
  courseHead: string;
  sections: { name: string; meta: string; desc: string; domains: { n: string }[] }[];
  sample: { crumb: string; title: string; body: string; work: string[]; skill: string };
  skillText: string;
  practiceText: string;
  ctaHead: string;
};

export const exams: Record<ExamKey, ExamContent> = {
  sat: {
    name: "SAT",
    title: "SAT prep that teaches the skill behind every question.",
    lead: "Reading and Writing and Math, organized by the domains and skills the digital SAT tests, with lessons, practice and mastery tracking.",
    cta: "Start the SAT diagnostic",
    facts: [{ k: "Sections", v: "2" }, { k: "Questions on the test", v: "98" }, { k: "Test length", v: "2 hr 14 min" }, { k: "Aptora diagnostic", v: "36 min" }],
    courseHead: "Two courses, organized by the eight domains of the digital SAT.",
    sections: [
      { name: "Reading and Writing", meta: "54 questions · 64 min", desc: "Short passages, each with one question. Vocabulary in context, evidence, structure and grammar.", domains: [{ n: "Information and Ideas" }, { n: "Craft and Structure" }, { n: "Expression of Ideas" }, { n: "Standard English Conventions" }] },
      { name: "Math", meta: "44 questions · 70 min", desc: "Algebra through trigonometry, with the built-in graphing calculator taught alongside.", domains: [{ n: "Algebra" }, { n: "Advanced Math" }, { n: "Problem-Solving and Data Analysis" }, { n: "Geometry and Trigonometry" }] },
    ],
    sample: {
      crumb: "SAT Math · Algebra · Systems of linear equations",
      title: "Solving a system by elimination",
      body: "When one variable has opposite coefficients in the two equations, add the equations. That variable cancels, leaving one equation with one unknown.",
      work: ["  3x + 2y = 16", "+  x − 2y = 0", "  4x      = 16   →   x = 4"],
      skill: "Eliminate a variable by adding equations",
    },
    skillText: "The SAT course is split into skills across its 8 domains, and every skill has its own mastery level. Lessons are being added skill by skill.",
    practiceText: "Practice questions with explanations, timed practice sets, and an adaptive SAT diagnostic in the digital format.",
    ctaHead: "Take the SAT diagnostic and get your plan.",
  },
  act: {
    name: "ACT",
    title: "ACT prep for English, Math and Reading.",
    lead: "English, Math and Reading, organized by the skills the ACT tests, with timed practice paced like the real test. Science and Writing come after launch.",
    cta: "Start the ACT diagnostic",
    facts: [{ k: "Core sections", v: "3" }, { k: "Questions on the test", v: "131" }, { k: "Test length", v: "2 hr 5 min" }, { k: "Aptora diagnostic", v: "30 min" }],
    courseHead: "Three core courses, with Science and Writing to follow after launch.",
    sections: [
      { name: "English", meta: "50 questions · 35 min", desc: "Grammar, punctuation and revising passages for clarity and purpose.", domains: [{ n: "Production of Writing" }, { n: "Knowledge of Language" }, { n: "Conventions of Standard English" }] },
      { name: "Math", meta: "45 questions · 50 min", desc: "Pre-algebra through trigonometry, with a focus on modeling.", domains: [{ n: "Number and Quantity" }, { n: "Algebra" }, { n: "Functions" }, { n: "Geometry" }, { n: "Statistics and Probability" }, { n: "Integrating Essential Skills" }, { n: "Modeling" }] },
      { name: "Reading", meta: "36 questions · 40 min", desc: "Four passages, each with a strategy for finding evidence fast.", domains: [{ n: "Key Ideas and Details" }, { n: "Craft and Structure" }, { n: "Integration of Knowledge and Ideas" }] },
      { name: "Science", meta: "Optional · 40 questions · 40 min", desc: "Reading data and experiments. No memorized science required. Course coming after launch.", domains: [{ n: "Interpretation of Data" }, { n: "Scientific Investigation" }, { n: "Evaluating Arguments and Models" }] },
      { name: "Writing", meta: "Optional · 40 min", desc: "Plan, structure and revise an argumentative essay. Course coming after launch.", domains: [{ n: "Ideas and Analysis" }, { n: "Development and Support" }, { n: "Organization and Language" }] },
    ],
    sample: {
      crumb: "ACT English · Conventions of Standard English",
      title: "Fixing a comma splice",
      body: "Two complete sentences can't be joined by a comma alone. Use a period, a semicolon, or a comma plus a word like and, but or so.",
      work: ["✗  The bus was late, we missed the start.", "✓  The bus was late; we missed the start.", "✓  The bus was late, so we missed the start."],
      skill: "Join independent clauses correctly",
    },
    skillText: "The ACT course is split into skills by section and domain, and every skill has its own mastery level. Lessons are being added skill by skill.",
    practiceText: "Practice questions with explanations, timed practice sets paced like the real test, and a 30-minute ACT diagnostic. Full-length ACT practice tests are planned for launch.",
    ctaHead: "Take the ACT diagnostic and get your plan.",
  },
};
