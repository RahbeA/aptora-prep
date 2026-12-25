import fs from "node:fs";
import path from "node:path";
import { test, expect } from "@playwright/test";
import {
  PASSWORD,
  answerModule,
  assertResultsMatchApi,
  debug,
  login,
  noSideScroll,
  onboardAct,
  shot as snap,
  sitDiagnostic,
  submitModule,
} from "./helpers";

const ROOT = path.resolve(process.cwd(), "..");
// Every screenshot point also checks the page doesn't scroll sideways (T8).
const shot: typeof snap = async (page, scenario, name) => {
  await noSideScroll(page);
  return snap(page, scenario, name);
};
const EXAMPLE = JSON.parse(
  fs.readFileSync(path.join(ROOT, "backend/learning/content/act/diagnostic/example_responses.json"), "utf8"),
).responses as { item: string; choice: number | null; guessed?: boolean }[];
const EXAMPLE_MAP = Object.fromEntries(EXAMPLE.map((r) => [r.item, r]));
const EXPECTED = JSON.parse(
  fs.readFileSync(path.join(ROOT, "backend/learning/content/act/diagnostic/example_result.json"), "utf8"),
);

async function runUntilDone(page: Parameters<typeof login>[0], email: string, opts: { math1?: "right" | "wrong"; science: boolean; mode?: "right" | "wrong" | "example" | "rush" }) {
  const mode = opts.mode || (opts.math1 === "wrong" ? "wrong" : "right");
  // Poll until results, by time rather than a fixed number of passes: each module takes a few passes
  // (transition, intro, answers, submit), so with Science included a 20-pass budget ran out mid-Science.
  const deadline = Date.now() + 180_000;
  while (Date.now() < deadline) {
    if (page.url().includes("/results/")) return;
    const cont = page.getByRole("button", { name: "Continue" });
    if (await cont.isVisible().catch(() => false)) await cont.click();
    const startSection = page.getByTestId("start-section");
    if (await startSection.isVisible().catch(() => false)) await startSection.click();
    if (await page.getByTestId("include-science").isVisible().catch(() => false)) {
      await shot(page, email.split("@")[0], "science-optin");
      await page.getByTestId(opts.science ? "include-science" : "skip-science").click({ timeout: 8000 });
      if (!opts.science) {
        await page.waitForURL(/results/, { timeout: 20_000 });
        return;
      }
      await page.waitForTimeout(500);
      continue;
    }
    if (await page.getByTestId("submit-module").isVisible().catch(() => false) || await page.getByTestId("next-q").isVisible().catch(() => false)) {
      const info = (await debug(page, "answers")) as { module: string };
      const use = info.module === "M1" && opts.math1 === "wrong" && mode !== "example" ? "wrong" : mode;
      await answerModule(page, email, use as "right", EXAMPLE_MAP, "api");
      await shot(page, email.split("@")[0], `module-${info.module || "x"}`);
      await submitModule(page);
      continue;
    }
    await page.waitForTimeout(300);
  }
  throw new Error(`ACT diagnostic did not reach results within 3 minutes (stuck at ${page.url()})`);
}

test.describe.serial("ACT-DX1 e2e", () => {
  test("1 strong ACT student", async ({ page }) => {
    await login(page, "dx1.strong@aptora.test", true);
    await page.goto("/app/act-diagnostic");
    await runUntilDone(page, "dx1.strong@aptora.test", { math1: "right", science: true, mode: "right" });
    await page.waitForURL(/results/, { timeout: 20_000 }).catch(() => {});
    await expect(page.getByTestId("act-results")).toBeVisible();
    await expect(page.getByTestId("section-science")).toBeVisible();
    const json = await assertResultsMatchApi(page);
    expect(json.result.composite.range[1]).toBeGreaterThanOrEqual(25);
    await shot(page, "strong", "results");
  });

  test("2 weak ACT student", async ({ page }) => {
    await login(page, "dx1.weak@aptora.test", true);
    await page.goto("/app/act-diagnostic");
    await runUntilDone(page, "dx1.weak@aptora.test", { math1: "wrong", science: false, mode: "wrong" });
    await page.waitForURL(/results/, { timeout: 20_000 });
    await expect(page.getByTestId("act-results")).toBeVisible();
    await expect(page.getByTestId("composite-range")).toBeVisible();
    await expect(page.getByTestId("section-science")).toHaveCount(0);
    await expect(page.getByTestId("priorities")).toBeVisible();
    await assertResultsMatchApi(page);
    await shot(page, "weak", "results");
  });

  test("3 routing boundary", async ({ page }) => {
    await login(page, "dx1.boundary@aptora.test", true);
    await page.goto("/app/act-diagnostic");
    await answerModule(page, "dx1.boundary@aptora.test", "right");
    await submitModule(page);
    const m1 = (await debug(page, "answers")) as { questions: { id: number; answer: number }[] };
    // M1 has 6 questions in ACT-DX1; the boundary below answers the first 5 (3 sure + 2 guessed right = 4 points).
    expect(m1.questions.length).toBe(6);
    // 3 sure + 2 guessed via API then check UI module
    const id = (await page.request.post("/api/learning/act-diagnostic/start/", { data: {}, headers: { "Content-Type": "application/json" } })).json;
    void id;
    const cookies = await page.context().cookies();
    const token = cookies.find((c) => c.name === "csrftoken")?.value || "";
    const start = await page.request.post("/api/learning/act-diagnostic/start/", { data: {}, headers: { "X-CSRFToken": token, "Content-Type": "application/json" } });
    const attempt = await start.json();
    for (let i = 0; i < m1.questions.length; i++) {
      const q = m1.questions[i];
      const choice = i < 5 ? q.answer : null;
      await page.request.put(`/api/learning/act-diagnostic/${attempt.id}/answer/`, {
        data: { question: q.id, choice, guessed: i === 3 || i === 4, flagged: false, time_ms: 15000 },
        headers: { "X-CSRFToken": token, "Content-Type": "application/json" },
      });
    }
    await page.request.post(`/api/learning/act-diagnostic/${attempt.id}/submit-module/`, {
      data: {},
      headers: { "X-CSRFToken": token, "Content-Type": "application/json" },
    });
    await page.goto("/app/act-diagnostic");
    await expect(page.getByText(/Math/)).toBeVisible();
    const nxt = await debug(page, "answers");
    expect(nxt.module).toBe("M2H");
    await shot(page, "boundary", "hard-math");
  });

  test("4 time runs out in Reading", async ({ page }) => {
    await login(page, "dx1.time@aptora.test", true);
    await page.goto("/app/act-diagnostic");
    for (const _ of ["E", "M1", "M2"]) {
      await answerModule(page, "dx1.time@aptora.test", "right");
      await submitModule(page);
    }
    expect((await debug(page, "answers")).module).toBe("R");
    await debug(page, "expire");
    await page.reload();
    // Reading was submitted for time; skip the optional Science once, then wait for results. (Clicking
    // twice raced the navigation: the second click waited on a button that was already going away.)
    const skip = page.getByTestId("skip-science");
    await expect(skip.or(page.getByTestId("act-results"))).toBeVisible({ timeout: 20_000 });
    if (await skip.isVisible()) await skip.click();
    await page.waitForURL(/results/, { timeout: 30_000 });
    await expect(page.getByTestId("pacing")).toContainText(/running out/i);
    await shot(page, "time", "results");
  });

  test("5 rusher", async ({ page }) => {
    await login(page, "dx1.rusher@aptora.test", true);
    await page.goto("/app/act-diagnostic");
    await runUntilDone(page, "dx1.rusher@aptora.test", { math1: "wrong", science: false, mode: "rush" });
    await expect(page.getByTestId("pacing")).toContainText(/rush/i);
    await shot(page, "rusher", "results");
  });

  test("6 refresh and re-login", async ({ page }) => {
    await login(page, "dx1.refresh@aptora.test", true);
    await page.goto("/app/act-diagnostic");
    await answerModule(page, "dx1.refresh@aptora.test", "right");
    const t1 = await page.getByTestId("timer").innerText();
    await page.reload();
    await expect(page.getByTestId("timer")).toBeVisible();
    const t2 = await page.getByTestId("timer").innerText();
    expect(t2 <= t1 || t2.split(":")[0] === t1.split(":")[0]).toBeTruthy();
    await page.request.post("/api/auth/logout/", { data: {} });
    await login(page, "dx1.refresh@aptora.test");
    await page.goto("/app/act-diagnostic");
    // Resumes in English (on the review step, so the submit dialog also names it).
    await expect(page.getByRole("heading", { name: /ACT diagnostic · English/ })).toBeVisible();
    await shot(page, "refresh", "resumed");
  });

  test("7 known answers", async ({ page }) => {
    await login(page, "dx1.known@aptora.test", true);
    await page.goto("/app/act-diagnostic");
    await runUntilDone(page, "dx1.known@aptora.test", { science: false, mode: "example" });
    await expect(page.getByTestId("priorities")).toContainText("Key ideas and details");
    await expect(page.getByTestId("priorities")).toContainText("Algebra");
    await expect(page.getByTestId("pacing")).toContainText(/rush/i);
    const json = await assertResultsMatchApi(page);
    expect(json.result.composite.estimate).toBe(EXPECTED.composite.estimate);
    const eScore = Number(await page.getByTestId("section-english-score").innerText());
    const mScore = Number(await page.getByTestId("section-math-score").innerText());
    const rScore = Number(await page.getByTestId("section-reading-score").innerText());
    expect(eScore).toBe(json.result.sections.english.estimate);
    expect(mScore).toBe(json.result.sections.math.estimate);
    expect(rScore).toBe(json.result.sections.reading.estimate);
    const rounded = Math.floor((eScore + mScore + rScore) / 3 + 0.5);
    await expect(page.getByTestId("composite-score")).toContainText(String(json.result.composite.estimate));
    expect(json.result.composite.estimate).toBe(rounded);
    for (const k of ["english", "math", "reading"] as const) {
      await expect(page.getByTestId(`section-${k}`)).not.toHaveText(/\d+[–-]\d+/);
    }
    const pageText = await page.getByTestId("act-results").innerText();
    expect(pageText).not.toMatch(/\b(?:E|M1|M2E|M2H|R|S) · Q\d/);
    expect(pageText).not.toMatch(/\bM2[EH]\b/);
    const e7 = json.review.find((item: { section: string; num: number }) => item.section === "English" && item.num === 7);
    const m2 = json.review.find((item: { section: string; num: number }) => item.section === "Math" && item.num === 2);
    expect(e7.category).toBe("Sentence structure");
    expect(m2.category).toBe("Algebra");
    // The answer review and the skill list start closed; the review opens on the missed questions.
    await expect(page.getByTestId("answer-review").locator("article")).toHaveCount(0);
    await expect(page.getByTestId("all-skills")).toBeHidden();
    await page.getByTestId("toggle-review").click();
    const missedCount = json.review.filter((item: { correct: boolean }) => !item.correct).length;
    if (missedCount > 0 && missedCount < json.review.length) {
      await expect(page.getByTestId("answer-review").locator("article")).toHaveCount(missedCount);
      await page.getByRole("button", { name: /^All \(/ }).click();
    }
    await expect(page.getByTestId("answer-review").locator("article")).toHaveCount(json.review.length);
    await page.getByTestId("toggle-skills").click();
    await expect(page.getByTestId("all-skills")).toBeVisible();
    await expect(page.getByTestId("review-english-q7")).toContainText("Sentence structure");
    await expect(page.getByTestId("review-math-q2")).toContainText("Algebra");
    await expect(page.getByTestId("categories")).toContainText("Sentence structure");
    await expect(page.getByTestId("categories")).toContainText("Algebra");
    await shot(page, "known", "results");
    const shots = path.resolve(ROOT, "e2e/artifacts/solid-scores");
    fs.mkdirSync(shots, { recursive: true });
    const banner = page.getByTestId("act-results").locator(":scope > section").first();
    const grid = page.getByTestId("section-scores");
    const b = await banner.boundingBox();
    const g = await grid.boundingBox();
    if (b && g) {
      await page.screenshot({
        path: path.join(shots, "top.png"),
        clip: { x: b.x, y: b.y, width: b.width, height: g.y + g.height - b.y },
      });
    }
    await page.getByTestId("review-english-q1").screenshot({ path: path.join(shots, "english.png") });
    await page.getByTestId("review-math-q6").screenshot({ path: path.join(shots, "math-q6.png") });
    await page.getByTestId("show-passage-reading-q7").locator("summary").click();
    await expect(page.getByTestId("show-passage-reading-q7")).toHaveAttribute("open", "");
    await noSideScroll(page);
    await page.getByTestId("review-reading-q7").screenshot({ path: path.join(shots, "reading-q7.png") });
    await page.getByTestId("review-math-q6").screenshot({ path: path.join(shots, "math-q6-table.png") });
  });

  test("8 completed student lands on dashboard", async ({ page }) => {
    await login(page, "dx1.strong@aptora.test");
    await expect(page).toHaveURL(/dashboard/);
    await page.getByTestId("open-results").click();
    await expect(page.getByTestId("act-results")).toBeVisible();
    await page.goto("/app/act-diagnostic");
    await expect(page).toHaveURL(/results/);
    await shot(page, "done", "dashboard-results");
  });

  test("9 skip then take later", async ({ page }) => {
    await login(page, "dx1.skip@aptora.test");
    await onboardAct(page, "act");
    await page.getByTestId("skip-dx").click();
    await expect(page.getByTestId("take-dx-card")).toBeVisible();
    await shot(page, "skip", "dashboard-card");
    // Before the diagnostic the hero is the only "Start diagnostic" on the page: no plan list repeating it.
    await expect(page.getByTestId("todays-plan")).toHaveCount(0);
    // Setup is done, so the home button opens the first section's intro directly, not onboarding again.
    await page.getByRole("link", { name: /start diagnostic/i }).click();
    await expect(page).toHaveURL(/act-diagnostic/);
    await expect(page.getByTestId("start-section")).toBeVisible();
  });

  test("10 exam both choose-first; SAT unchanged", async ({ page }) => {
    await login(page, "dx1.both@aptora.test");
    await onboardAct(page, "both");
    await expect(page.getByTestId("choose-first")).toBeVisible();
    await shot(page, "both", "choose-first");
    await page.goto("/login");
    await page.request.post("/api/auth/logout/", { data: {} });
    await login(page, "dx1.sat@aptora.test");
    await onboardAct(page, "sat");
    await expect(page.getByTestId("dx-intro")).toContainText(/Questions/);
    await expect(page.getByTestId("dx-intro")).not.toContainText("About 30 min");
    await shot(page, "sat", "intro");
  });

  test("11 parent never sees diagnostic", async ({ page }) => {
    await login(page, "dx1.parent@aptora.test");
    await expect(page).toHaveURL(/parent/);
    await expect(page.getByText(/diagnostic/i)).toHaveCount(0);
    await page.goto("/app/act-diagnostic");
    await expect(page).not.toHaveURL(/act-diagnostic/);
    await shot(page, "parent", "dashboard");
  });

  test("12 leak check", async ({ page }) => {
    const leaks: string[] = [];
    page.on("response", async (res) => {
      if (!res.url().includes("/api/learning/act-diagnostic/") || res.url().includes("results")) return;
      if (res.url().includes("submit-module")) return;
      const ct = res.headers()["content-type"] || "";
      if (!ct.includes("json")) return;
      const body = await res.json().catch(() => null);
      const text = JSON.stringify(body);
      if (!body || body.phase === "done") return;
      if (body.questions) {
        for (const q of body.questions) {
          for (const k of ["answer", "explanation", "distractors", "correct", "trap"]) {
            if (k in q) leaks.push(`${res.url()} question.${k}`);
          }
        }
      }
      if (/"explanation"/.test(text) && !res.url().includes("results")) leaks.push(`${res.url()} explanation`);
    });
    await login(page, "dx1.done@aptora.test", true);
    await page.goto("/app/act-diagnostic");
    await runUntilDone(page, "dx1.done@aptora.test", { science: false, mode: "right" });
    expect(leaks).toEqual([]);
  });

  test("13 mobile 390px scenarios 1 and 7", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await login(page, "dx1.strong@aptora.test");
    await page.getByTestId("open-results").click();
    await shot(page, "strong-mobile", "results");
    await page.request.post("/api/auth/logout/", { data: {} });
    await login(page, "dx1.known@aptora.test");
    await page.goto("/app/dashboard");
    await page.getByTestId("open-results").click();
    await expect(page.getByTestId("composite-score")).toBeVisible();
    await expect(page.getByTestId("composite-range")).toContainText("Likely between");
    await shot(page, "known-mobile", "results");
  });
});

void PASSWORD;
