// Already in the main bundle (App.tsx imports findPost from it eagerly), so the meta adds no bytes.
import { posts } from "./content/blog";
import { diagnostics } from "./diagnostics";
import { FEATURE_TUTOR } from "./lib/features";

/**
 * Launch switch. Until launch day (Jan 15, 2027) "/" is the pre-launch waitlist landing (with the
 * Actillion promo and free diagnostics) and the app's new homepage is previewable at /preview/home.
 * On launch day flip this to true: "/" becomes the app homepage and the waitlist page stays at /waitlist.
 */
export const LAUNCHED = false;

/** Every URL in the app, so links never drift from the router. */
export const paths = {
  home: "/",
  sat: "/sat",
  act: "/act",
  parents: "/parents",
  pricing: "/pricing",
  about: "/about",
  faq: "/faq",
  blog: "/blog",
  blogPost: (slug: string) => `/blog/${slug}`,
  contact: "/contact",
  terms: "/terms",
  privacy: "/privacy",
  login: "/login",
  signup: "/signup",
  forgot: "/forgot-password",
  reset: "/reset-password",
  verify: "/verify-email",
  // Student app
  dashboard: "/app/dashboard",
  onboarding: "/app/onboarding",
  courses: "/app/courses",
  course: (slug: string) => `/app/courses/${slug}`,
  // A course-map unit has no legacy course (slug ""): the unit page reads only :unit, so any segment fills :course.
  unit: (course: string, unit: string) => `/app/courses/${course || "map"}/units/${unit}`,
  /** A list filtered to one course, or unfiltered for a course-map unit's empty course slug. */
  forCourse: (list: string, course: string) => (course ? `${list}?course=${course}` : list),
  chapter: (slug: string) => `/app/chapters/${slug}`,
  lesson: (slug: string) => `/app/lessons/${slug}`,
  practice: "/app/practice",
  review: "/app/review",
  flashcards: "/app/flashcards",
  assessments: "/app/assessments",
  actDiagnostic: "/app/act-diagnostic",
  actTests: "/app/act-tests",
  actTest: (id: number | string) => `/app/act-test/${id}`,
  actTestResults: (id: number | string) => `/app/act-test/${id}/results`,
  satTests: "/app/sat-tests",
  satTest: (id: number | string) => `/app/sat-test/${id}`,
  satTestResults: (id: number | string) => `/app/sat-test/${id}/results`,
  games: "/app/games",
  tutor: "/app/tutor",
  progress: "/app/progress",
  skills: "/app/skills",
  skill: (slug: string) => `/app/skills/${slug}`,
  goals: "/app/goals",
  achievements: "/app/achievements",
  profile: "/app/profile",
  settings: "/app/settings",
  notifications: "/app/notifications",
  search: "/app/search",
  aceCustomize: "/app/ace",
  // Parent app
  parentDashboard: "/parent/dashboard",
  parentOnboarding: "/parent/onboarding",
  parentStudents: "/parent/students",
  parentReports: "/parent/reports",
  parentSettings: "/parent/settings",
  parentNotifications: "/parent/notifications",
  // System
  maintenance: "/maintenance",
  /** B2: a parent pays for a student's Pro from the student's link. */
  pay: "/pay",
  designSystem: "/dev/design-system",
  states: "/dev/states",
  gameKit: "/dev/game-kit",
  courseKit: "/dev/course-kit",
  waitlist: "/waitlist",
  homePreview: "/preview/home",
  // Free pre-launch tools (from the waitlist site)
  diagnostics: "/diagnostics",
  diagnostic: (slug: string) => `/diagnostics/${slug}`,
  balanceSim: "/simulators/balance",
  actillion: "/actillion",
} as const;

const titles: Record<string, string> = {
  [paths.home]: LAUNCHED ? "Aptora | SAT and ACT prep built on mastery" : "Aptora | A Smarter Way to Prepare for the ACT & SAT",
  [paths.homePreview]: "Aptora | SAT and ACT prep built on mastery",
  [paths.diagnostics]: "Free ACT & SAT Diagnostics | Aptora",
  [paths.balanceSim]: "The Balance Scale: Free Algebra Simulator | Aptora",
  [paths.actillion]: "Actillion: The Daily ACT & SAT Climb | Aptora",
  ...Object.fromEntries(diagnostics.map((d) => [`/diagnostics/${d.slug}`, `${d.title}: Free ${d.subject} Diagnostic | Aptora`])),
  [paths.about]: "About | Aptora",
  [paths.blog]: "Blog | Aptora",
  [paths.login]: "Log in | Aptora",
  [paths.signup]: "Create your account | Aptora",
  [paths.forgot]: "Reset your password | Aptora",
  [paths.reset]: "Choose a new password | Aptora",
  [paths.verify]: "Verify your email | Aptora",
  [paths.sat]: "SAT prep | Aptora",
  [paths.act]: "ACT prep | Aptora",
  [paths.pricing]: "Pricing | Aptora",
  [paths.parents]: "For parents | Aptora",
  [paths.faq]: "FAQ | Aptora",
  [paths.terms]: "Terms of Service | Aptora",
  [paths.privacy]: "Privacy Policy | Aptora",
  [paths.contact]: "Contact | Aptora",
  [paths.waitlist]: "Aptora | Join the waitlist",
  [paths.maintenance]: "Down for maintenance | Aptora",
  [paths.dashboard]: "Home | Aptora",
  [paths.onboarding]: "Get started | Aptora",
  [paths.courses]: "Learn | Aptora",
  [paths.practice]: "Practice | Aptora",
  [paths.review]: "Mistake review | Aptora",
  [paths.flashcards]: "Flashcards | Aptora",
  [paths.assessments]: "Tests | Aptora",
  [paths.actDiagnostic]: "Diagnostic | Aptora",
  [paths.games]: "Games | Aptora",
  ...(FEATURE_TUTOR ? { [paths.tutor]: "Ask Ace | Aptora" } : {}),
  [paths.progress]: "Progress | Aptora",
  [paths.skills]: "Skill map | Aptora",
  [paths.goals]: "Goals | Aptora",
  [paths.achievements]: "Achievements | Aptora",
  [paths.profile]: "Account | Aptora",
  [paths.settings]: "Settings | Aptora",
  [paths.notifications]: "Notifications | Aptora",
  [paths.search]: "Search | Aptora",
  [paths.aceCustomize]: "Customize Ace | Aptora",
  [paths.parentDashboard]: "Overview | Aptora",
  [paths.parentOnboarding]: "Connect your student | Aptora",
  [paths.parentStudents]: "My student | Aptora",
  [paths.parentReports]: "Reports | Aptora",
  [paths.parentSettings]: "Settings | Aptora",
  [paths.parentNotifications]: "Notifications | Aptora",
  [paths.designSystem]: "Design system | Aptora",
  [paths.states]: "States | Aptora",
  [paths.gameKit]: "Game kit | Aptora",
  [paths.courseKit]: "Course kit | Aptora",
};
export const defaultTitle = titles[paths.home];

/** Tab title for a path. Blog posts register theirs via `postTitle`. */
export function titleFor(pathname: string, postTitle?: (slug: string) => string | undefined) {
  const path = pathname.replace(/(.)\/$/, "$1");
  if (titles[path]) return titles[path];
  const app = (
    [[/^\/app\/(courses|chapters)\//, "Learn"], [/^\/app\/lessons\//, "Lesson"], [/^\/app\/skills\//, "Skill"], [/^\/app\/(assessments|act-diagnostic)\//, "Diagnostic"], [/^\/app\/act-tests?\b/, "Practice test"], [/^\/app\/sat-tests?\b/, "Practice test"], [/^\/app\/results\//, "Results"], [/^\/app\/practice\//, "Practice"], ...(FEATURE_TUTOR ? [[/^\/app\/tutor\//, "Ask Ace"] as const] : []), [/^\/app\/games\//, "Games"]] as const
  ).find(([re]) => re.test(path));
  if (app) return `${app[1]} | Aptora`;
  const post = path.match(/^\/blog\/([^/]+)$/);
  const t = post && postTitle?.(post[1]);
  return t ? `${t} | Aptora` : defaultTitle;
}

/** Where a signed-in user's app starts, by role. */
export const homeFor = (role: string | null | undefined) => (role === "parent" ? paths.parentDashboard : paths.dashboard);
export const onboardingFor = (role: string | null | undefined) => (role === "parent" ? paths.parentOnboarding : paths.onboarding);

/** Only same-site paths are allowed as a post-login destination. */
export const safeNext = (next: string | null) => (next && next.startsWith("/") && !next.startsWith("//") ? next : null);

/** Per-page description and share image for pre-rendered pages. Pages without an entry keep index.html's defaults. */
export type PageMeta = {
  description?: string;
  image?: string;
  imageAlt?: string;
  /** Canonical path when it isn't the page's own path (e.g. a duplicate of another page). */
  canonical?: string;
  /** Keep the page out of search results. */
  noindex?: boolean;
};
const waitlistDescription =
  "Aptora is an upcoming ACT and SAT study platform with structured courses, online practice questions and progress tracking. Join the waitlist for early access.";

/**
 * Every pre-rendered page needs its own description. The build fails if one is missing or shared,
 * unless the page sets `canonical` to another page (see scripts/page-meta-check.mjs).
 * Canonical paths never end in "/" (except the homepage): see docs/BUILD_STATUS.md, cross-lane requests.
 */
export const pageMeta: Record<string, PageMeta> = {
  ...(LAUNCHED
    ? {
        [paths.home]: {
          description:
            "ACT and SAT prep with lessons, practice and mastery tracking, built around a daily plan. Start with a free diagnostic. Free plan, or Pro at $25 a month.",
        },
        [paths.waitlist]: {
          description: "Join the Aptora waitlist for news about ACT and SAT prep. The first 100 people on the list get Aptora Pro free, for good, while spots remain.",
        },
      }
    : {
        [paths.home]: { description: waitlistDescription },
        // Until launch /waitlist duplicates "/", and the new homepage is only a preview.
        [paths.waitlist]: { canonical: paths.home, description: waitlistDescription },
        [paths.homePreview]: {
          noindex: true,
          description: "A preview of Aptora's next homepage: ACT lessons, SAT practice, mastery tracking and a daily plan.",
        },
      }),
  [paths.sat]: {
    description: "Aptora's SAT course covers Reading and Writing and Math, organized by the skills the digital SAT tests, with a diagnostic, practice and mastery tracking. SAT lessons come after launch.",
  },
  [paths.act]: {
    description: "Aptora's ACT course covers English, Math and Reading, organized by the skills the ACT tests, with lessons, practice and mastery tracking.",
  },
  [paths.pricing]: {
    description: "Aptora pricing: a Free plan, and Pro at $25 a month with your price locked in. The first 100 people on the waitlist get Pro free, while spots remain.",
  },
  [paths.parents]: {
    description: "How parents follow a student's ACT or SAT prep on Aptora: a free parent account, sharing the student controls, and weekly email summaries.",
  },
  [paths.about]: {
    description: "Why we built Aptora: ACT and SAT prep that teaches the concept before the questions and measures mastery honestly. Meet Ace, our mascot.",
  },
  [paths.faq]: {
    description: "Answers to common questions about Aptora: how the daily plan works, ACT and SAT coverage, student and parent accounts, and practice questions.",
  },
  [paths.terms]: { description: "The terms of service for using Aptora, the ACT and SAT prep platform." },
  [paths.privacy]: { description: "How Aptora collects, uses and protects the data of students and parents who use the platform." },
  [paths.contact]: { description: "Get in touch with the Aptora team about ACT and SAT prep, your account, or anything else." },
  [paths.maintenance]: { description: "Aptora is down for maintenance and will be back shortly." },
  [paths.blog]: {
    description: "ACT and SAT study tips from the Aptora team: choosing a test, reading and writing, math, study habits, test day and advice for parents.",
  },
  ...Object.fromEntries(posts.map((p) => [paths.blogPost(p.slug), { description: p.excerpt }])),
  [paths.diagnostics]: {
    description: "Free 10-question diagnostics in math, English and reading. Find your strengths and weak spots in minutes.",
  },
  [paths.balanceSim]: {
    description: "Solve equations by keeping a scale level. A free interactive simulator from Aptora's ACT and SAT courses.",
  },
  [paths.actillion]: {
    description:
      "7 prompts a day, 25 seconds each. Name a right answer nobody else thought of and fly higher. A free daily ACT and SAT game from Aptora.",
    image: "/og-actillion.png",
    imageAlt: "Actillion: the daily ACT and SAT climb. Ace rides a rocket trail into space.",
  },
  ...Object.fromEntries(diagnostics.map((d) => [`/diagnostics/${d.slug}`, { description: `${d.tagline} ${d.blurb}` }])),
};
