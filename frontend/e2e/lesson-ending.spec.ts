import { expect, test, type Page } from "@playwright/test";

// UX sweep (w2 findings 4, 8, 9): how a lesson counts its steps, ends, and ties in its mastery check.
// Every /api call is mocked, so this needs only the Vite server: npx playwright test lesson-ending --project=chromium
test.use({ viewport: { width: 375, height: 760 } });

const user = { first_name: "Sam", name: "Sam T", email: "sam@aptora.test", role: "student", grade: "10", email_verified: true, joined: "2026-01-01", prefs: {}, has_password: true, google: false };
type Last = { session: number; right: number; total: number; passed: boolean } | null;
const lesson = (last: Last, step: number, completed = false) => ({
  slug: "strat", title: "Pacing the English test", minutes: 10, xp: 20, math: false,
  course: { slug: "act-english", title: "ACT English" }, unit: { slug: "u", name: "Strategy" }, chapter: { slug: "c", n: "1", name: "Pacing" },
  steps: [
    { kind: "idea", label: "Trap spotlight", title: "The trap", body: ["Watch out for running out of time."] },
    { kind: "mastery", label: "Mastery check", title: "Pacing check", skills: ["pacing"], skill_names: ["Pacing"], count: 5, pass_pct: 80, need: 4, last },
    { kind: "idea", label: "Wrap up", title: "Remember", body: ["Two passes."] },
  ],
  outline: [{ slug: "strat", title: "Pacing the English test", status: "current" }],
  skills: [{ slug: "pacing", name: "Pacing", level: 0 }], locked: false, blocking: [],
  progress: { step, passed: [], completed, bookmarked: false, notes: "" },
  next: { slug: "next-one", title: "Comma splices", minutes: 8 },
});
const diagnostic = { kind: "diagnostic", title: "ACT diagnostic", reason: "It shows where your points are.", minutes: 30, to: "/app/diagnostic" };
const finish = (passed: boolean) => ({
  correct: passed ? 5 : 1, answered: 5, total: 5, seconds: 100, flagged: 0, missed: passed ? 0 : 4, bonus_xp: 0, mode: "mastery", results: [],
  mastery: {
    passed, right: passed ? 5 : 1, total: 5, need: 4, lesson: "strat", weakest: passed ? null : "pacing",
    skills: [{ slug: "pacing", name: "Pacing", right: passed ? 5 : 1, total: 5, level: 1, level_name: "Familiar" }],
    review: [{ slug: "strat", title: "Pacing the English test", minutes: 10 }],
  },
});
const question = { id: 1, kind: "mcq", data: {}, passage: "", table: null, prompt: "Pick one", choices: ["a", "b", "c", "d"], spr: false, math: false, difficulty: "easy", tag: "", exam: "act", skill: { slug: "pacing", name: "Pacing" } };

async function mock(page: Page, o: { lesson?: unknown; pick?: unknown; finished?: boolean; passed?: boolean }) {
  await page.route("**/api/**", (r) => {
    const u = new URL(r.request().url()).pathname;
    const j = (b: unknown) => r.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(b) });
    if (u.endsWith("/auth/me/")) return j({ user });
    if (u.endsWith("/learning/summary/")) return j({ onboarded: true });
    if (u.endsWith("/lessons/strat/complete/")) return j({ xp: 20, minutes: 10, skills: [{ slug: "pacing", name: "Pacing", from: "Not started", to: "Familiar" }] });
    if (u.endsWith("/lessons/strat/progress/")) return j({});
    if (u.endsWith("/lessons/strat/")) return j(o.lesson);
    if (u.endsWith("/knowledge/next-up/")) return j({ test: "ACT", basis: null, daily_goal: { minutes: 20, done: 0, met: false }, pick: o.pick ?? null });
    if (u.endsWith("/sessions/7/finish/")) return j(finish(!!o.passed));
    if (u.endsWith("/sessions/7/")) return j({ id: 7, mode: "mastery", title: "Pacing check", questions: [question], flagged: [], current: 0, time_limit: null, seconds: 0, finished: !!o.finished, deferred: true, mastery: { need: 4, lesson: "strat" } });
    return r.fulfill({ status: 500, contentType: "application/json", body: "{}" });
  });
}
const noSideScroll = async (page: Page) =>
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth)).toBe(true);

test("step count leaves out the Complete screen, and a skipped mastery check leads the ending", async ({ page }) => {
  await mock(page, { lesson: lesson(null, 0), pick: diagnostic });
  await page.goto("/app/lessons/strat");
  await expect(page.getByText("1 · START HERE", { exact: true })).toBeVisible();
  await expect(page.getByText("Step 1 of 3")).toBeVisible();
  await page.getByRole("button", { name: "Continue" }).click();
  await expect(page.getByText("No timer and no clock on screen")).toBeVisible();
  await page.getByRole("button", { name: "Continue" }).click();
  await page.getByRole("button", { name: /Finish lesson/ }).click();
  await expect(page.getByText("You finished Pacing the English test.")).toBeVisible();
  await expect(page.getByTestId("level-note")).toContainText("Familiar means");
  await expect(page.getByTestId("lesson-check")).toContainText("You haven't taken the check yet");
  await expect(page.getByTestId("lesson-next-up")).toHaveCount(0);
  await noSideScroll(page);
  await page.getByTestId("lesson-take-check").click();
  await expect(page.getByText("2 · MASTERY CHECK", { exact: true })).toBeVisible();
});

test("back from a failed check: the lesson carries on, and the ending says so kindly with the next lesson first", async ({ page }) => {
  await mock(page, { lesson: lesson({ session: 7, right: 1, total: 5, passed: false }, 1), pick: diagnostic });
  await page.goto("/app/lessons/strat?after=check");
  await expect(page.getByText("3 · WRAP UP", { exact: true })).toBeVisible();
  await expect(page).not.toHaveURL(/after=/);
  await page.getByRole("button", { name: /Finish lesson/ }).click();
  await expect(page.getByTestId("lesson-check")).toContainText("Not there yet: 1 of 5 right");
  await expect(page.getByRole("link", { name: "Next lesson: Comma splices" })).toHaveClass(/btn-primary/);
  await expect(page.getByTestId("lesson-next-up-cta")).toHaveClass(/btn-secondary/);
  await noSideScroll(page);
});

test("back from a check on a finished lesson lands on the Complete screen with the result", async ({ page }) => {
  await mock(page, { lesson: lesson({ session: 7, right: 5, total: 5, passed: true }, 1, true) });
  await page.goto("/app/lessons/strat?after=check");
  await expect(page.getByTestId("lesson-check")).toContainText("Passed: 5 of 5 right");
});

test("a failed mastery result is plain, shows no level word, and leads back to the lesson", async ({ page }) => {
  await mock(page, { finished: true, passed: false });
  await page.goto("/app/practice/session/7");
  await expect(page.getByText("Not there yet")).toBeVisible();
  await expect(page.getByTestId("mastery-next")).toContainText("Look back at the worked examples");
  await expect(page.getByText("Familiar")).toHaveCount(0);
  await expect(page.getByText(/mastery estimates/)).toHaveCount(0);
  await expect(page.getByTestId("mastery-back")).toHaveAttribute("href", "/app/lessons/strat?after=check");
  await noSideScroll(page);
});

test("a passed mastery result explains the levels, and the check runs with no clock", async ({ page }) => {
  await mock(page, { finished: true, passed: true });
  await page.goto("/app/practice/session/7");
  await expect(page.getByText("Each level shows")).toBeVisible();
  await page.unroute("**/api/**");
  await mock(page, { finished: false });
  await page.goto("/app/practice/session/7");
  await expect(page.getByText("You need 4 right to pass")).toBeVisible();
  await expect(page.getByRole("timer")).toHaveCount(0);
});
