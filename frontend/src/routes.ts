import { diagnostics } from "./diagnostics";

export type PageMeta = { path: string; title: string; description: string; image?: string; imageAlt?: string };

/** "/diagnostics/math/" -> "/diagnostics/math" */
export const normalizePath = (path: string) => (path.length > 1 ? path.replace(/\/+$/, "") : path) || "/";

/** Every page the build pre-renders. Each one gets its own index.html. */
export const pages: PageMeta[] = [
  {
    path: "/",
    title: "Aptora | A Smarter Way to Prepare for the ACT & SAT",
    description: "Aptora is an upcoming ACT and SAT study platform with structured courses, online practice questions and progress tracking. Join the waitlist for early access.",
  },
  {
    path: "/diagnostics",
    title: "Free ACT & SAT Diagnostics | Aptora",
    description: "Free 10-question diagnostics in math, English, reading and science. Find your strengths and weak spots in minutes.",
  },
  {
    path: "/simulators/balance",
    title: "The Balance Scale: Free Algebra Simulator | Aptora",
    description: "Solve equations by keeping a scale level. A free interactive simulator from Aptora's ACT and SAT courses.",
  },
  {
    path: "/actillion",
    title: "Actillion: The Daily ACT & SAT Climb | Aptora",
    description: "7 prompts a day, 25 seconds each. Name a right answer nobody else thought of and fly higher. A free daily ACT and SAT game from Aptora.",
    image: "/og-actillion.png",
    imageAlt: "Actillion: the daily ACT and SAT climb. Ace rides a rocket trail into space.",
  },
  ...diagnostics.map((d) => ({
    path: `/diagnostics/${d.slug}`,
    title: `${d.title}: Free ${d.subject} Diagnostic | Aptora`,
    description: `${d.tagline} ${d.blurb}`,
  })),
];
