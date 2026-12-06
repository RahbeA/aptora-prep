/** Copy for the SAT and ACT overview pages (/sat, /act). */
export type ExamKey = "sat" | "act";

export type ExamContent = {
  name: string;
  title: string;
  lead: string;
  cta: string;
  facts: { k: string; v: string }[];
  courseHead: string;
  sections: { name: string; meta: string; desc: string; domains: { n: string; c: string }[] }[];
  sample: { crumb: string; title: string; body: string; work: string[]; skill: string };
  skillText: string;
  practiceText: string;
  ctaHead: string;
};

export const exams: Record<ExamKey, ExamContent> = {
  sat: {
    name: "SAT",
    title: "SAT prep that teaches the skill behind every question.",
    lead: "Reading and Writing and Math, broken into the skills the digital SAT tests, with practice that adapts as you improve.",
    cta: "Start the SAT diagnostic",
    facts: [{ k: "Sections", v: "2" }, { k: "Skills", v: "116" }, { k: "Lessons", v: "100" }, { k: "Practice questions", v: "2,800+" }],
    courseHead: "Two courses, eight domains, every skill on the digital SAT.",
    sections: [
      { name: "Reading and Writing", meta: "54 questions · 64 min", desc: "Short passages, each with one question. Vocabulary in context, evidence, structure and grammar.", domains: [{ n: "Information and Ideas", c: "12 skills" }, { n: "Craft and Structure", c: "11 skills" }, { n: "Expression of Ideas", c: "9 skills" }, { n: "Standard English Conventions", c: "16 skills" }] },
      { name: "Math", meta: "44 questions · 70 min", desc: "Algebra through trigonometry, with the built-in graphing calculator taught alongside.", domains: [{ n: "Algebra", c: "19 skills" }, { n: "Advanced Math", c: "18 skills" }, { n: "Problem-Solving and Data Analysis", c: "20 skills" }, { n: "Geometry and Trigonometry", c: "11 skills" }] },
    ],
    sample: {
      crumb: "SAT Math · Algebra · Systems of linear equations",
      title: "Solving a system by elimination",
      body: "When one variable has opposite coefficients in the two equations, add the equations. That variable cancels, leaving one equation with one unknown.",
      work: ["  3x + 2y = 16", "+  x − 2y = 0", "  4x      = 16   →   x = 4"],
      skill: "Eliminate a variable by adding equations",
    },
    skillText: "The SAT course has 116 skills across 8 domains. Each one has its own lesson, practice set and mastery level.",
    practiceText: "Questions in the digital SAT format, timed modules, and full-length practice tests with domain-level results.",
    ctaHead: "Take the SAT diagnostic and get your plan.",
  },
  act: {
    name: "ACT",
    title: "ACT prep for all four sections, plus Writing.",
    lead: "English, Math, Reading and Science, taught skill by skill, with timed practice that matches the pace of the real test.",
    cta: "Start the ACT diagnostic",
    facts: [{ k: "Sections", v: "4 + Writing" }, { k: "Skills", v: "162" }, { k: "Lessons", v: "188" }, { k: "Practice questions", v: "3,400+" }],
    courseHead: "Four core courses and an optional Writing course.",
    sections: [
      { name: "English", meta: "50 questions · 35 min", desc: "Grammar, punctuation and revising passages for clarity and purpose.", domains: [{ n: "Production of Writing", c: "11 skills" }, { n: "Knowledge of Language", c: "7 skills" }, { n: "Conventions of Standard English", c: "18 skills" }] },
      { name: "Math", meta: "45 questions · 50 min", desc: "Pre-algebra through trigonometry, with a focus on modeling.", domains: [{ n: "Number and Quantity", c: "8 skills" }, { n: "Algebra", c: "12 skills" }, { n: "Functions", c: "10 skills" }, { n: "Geometry", c: "12 skills" }, { n: "Statistics and Probability", c: "8 skills" }, { n: "Integrating Essential Skills", c: "9 skills" }, { n: "Modeling", c: "6 skills" }] },
      { name: "Reading", meta: "36 questions · 40 min", desc: "Four passages, each with a strategy for finding evidence fast.", domains: [{ n: "Key Ideas and Details", c: "9 skills" }, { n: "Craft and Structure", c: "8 skills" }, { n: "Integration of Knowledge and Ideas", c: "7 skills" }] },
      { name: "Science", meta: "40 questions · 40 min", desc: "Reading data and experiments. No memorized science required.", domains: [{ n: "Interpretation of Data", c: "10 skills" }, { n: "Scientific Investigation", c: "8 skills" }, { n: "Evaluating Arguments and Models", c: "7 skills" }] },
      { name: "Writing", meta: "Optional · 40 min", desc: "Plan, structure and revise an argumentative essay.", domains: [{ n: "Ideas and Analysis", c: "3 skills" }, { n: "Development and Support", c: "3 skills" }, { n: "Organization and Language", c: "3 skills" }] },
    ],
    sample: {
      crumb: "ACT Science · Interpretation of Data",
      title: "Reading a trend from a table",
      body: "Before reading any numbers, find what changes and what is measured. Then check whether the measured value rises, falls, or does both.",
      work: ["Temperature (°C):  10  →  20  →  30", "Reaction time (s): 48  →  31  →  19", "As temperature increases, reaction time decreases."],
      skill: "Identify a trend in tabular data",
    },
    skillText: "The ACT course has 162 skills. Shared skills, like solving linear equations, count toward both exams if you also study for the SAT.",
    practiceText: "Timed section tests for all four sections, Science passages in the real format, and full-length practice exams.",
    ctaHead: "Take the ACT diagnostic and get your plan.",
  },
};
