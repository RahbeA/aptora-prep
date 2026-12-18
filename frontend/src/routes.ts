import { diagnostics } from "./diagnostics";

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
  unit: (course: string, unit: string) => `/app/courses/${course}/units/${unit}`,
  chapter: (slug: string) => `/app/chapters/${slug}`,
  lesson: (slug: string) => `/app/lessons/${slug}`,
  practice: "/app/practice",
  review: "/app/review",
  flashcards: "/app/flashcards",
  assessments: "/app/assessments",
  actDiagnostic: "/app/act-diagnostic",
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
  [paths.tutor]: "Ask Ace | Aptora",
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
    [[/^\/app\/(courses|chapters)\//, "Learn"], [/^\/app\/lessons\//, "Lesson"], [/^\/app\/skills\//, "Skill"], [/^\/app\/(assessments|act-diagnostic)\//, "Diagnostic"], [/^\/app\/results\//, "Results"], [/^\/app\/practice\//, "Practice"], [/^\/app\/tutor\//, "Ask Ace"], [/^\/app\/games\//, "Games"]] as const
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
export const pageMeta: Record<string, PageMeta> = {
  ...(LAUNCHED
    ? {}
    : {
        [paths.home]: {
          description:
            "Aptora is an upcoming ACT and SAT study platform with structured courses, online practice questions and progress tracking. Join the waitlist for early access.",
        },
        // Until launch /waitlist duplicates "/", and the new homepage is only a preview.
        [paths.waitlist]: {
          canonical: paths.home,
          description:
            "Aptora is an upcoming ACT and SAT study platform with structured courses, online practice questions and progress tracking. Join the waitlist for early access.",
        },
        [paths.homePreview]: { noindex: true },
      }),
  [paths.diagnostics]: {
    description: "Free 10-question diagnostics in math, English, reading and science. Find your strengths and weak spots in minutes.",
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
