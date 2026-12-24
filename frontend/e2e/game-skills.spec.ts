import { expect, test, type Request } from "@playwright/test";
import { GRAMMAR_ANSWERS, GRAMMAR_WRONG } from "../src/games/quick.ts";
import { GRAMMAR_PAIRS } from "../src/games/grammarBank.ts";
import { login } from "./helpers";

// C5: a finished game round sends per-skill results to the knowledge model (Lane 6). Needs Django with
// seed_demo_students. Checks the browser's request and the server's answer.
const WRONG_SKILLS = new Set([...GRAMMAR_WRONG.map(([, skill]) => skill), ...GRAMMAR_PAIRS.map(([, skill]) => skill)]);

test("A or B sends one grammar result per answer when the round ends", async ({ page }) => {
  test.setTimeout(120_000);
  await login(page, "dx1.known@aptora.test");
  await page.clock.install();
  await page.goto("/app/games/a-or-b");
  await page.getByRole("button", { name: /Start, 60 seconds/ }).click({ timeout: 60_000 });

  const picks: boolean[] = [];
  for (let i = 0; i < 4; i++) {
    const options = page.locator('button[aria-label^="A:"], button[aria-label^="B:"]');
    await expect(options).toHaveCount(2);
    await expect(options.first()).not.toHaveAttribute("aria-disabled", "true");
    const texts = await options.allInnerTexts();
    const right = texts.findIndex((t) => GRAMMAR_ANSWERS.some((r) => t.includes(r)));
    expect(right, `one option is a correct sentence: ${texts.join(" | ")}`).toBeGreaterThanOrEqual(0);
    const pickRight = i !== 2; // miss the third one on purpose
    await options.nth(pickRight ? right : 1 - right).click();
    picks.push(pickRight);
    await page.clock.runFor(pickRight ? 500 : 1800);
  }

  const sent = page.waitForRequest((r: Request) => r.url().includes("/api/knowledge/events/") && r.method() === "POST");
  await page.clock.runFor(61_000);
  const req = await sent;
  const body = req.postDataJSON() as { game: string; round_id: string; results: { skill: string; correct: boolean; seconds: number; choices: number }[] };
  expect(body.game).toBe("a-or-b");
  expect(body.round_id).toMatch(/^[0-9a-f-]{36}$/);
  expect(body.results.map((r) => r.correct)).toEqual(picks);
  for (const r of body.results) {
    expect(WRONG_SKILLS.has(r.skill), r.skill).toBe(true);
    expect(r.choices).toBe(2);
    expect(Number.isFinite(r.seconds) && r.seconds >= 0).toBe(true);
  }

  expect((await req.response())?.status()).toBe(201);
  await expect(page.getByRole("heading", { name: "Time’s up" })).toBeVisible();
});

test("Boss Level shows a not-ready notice for a unit without a review, never another unit's boss", async ({ page }) => {
  await login(page, "dx1.known@aptora.test");
  for (const unit of ["BOTH-ENG-U02", "BOTH-MATH-U99", ""]) {
    await page.goto(`/app/games/boss-level?unit=${unit}`);
    await expect(page.getByRole("heading", { name: "This unit's review isn't ready yet" })).toBeVisible();
    await expect(page.getByText(/Solve|x =/)).toHaveCount(0);
  }
  await page.goto("/app/games/boss-level?unit=BOTH-MATH-U01");
  await expect(page.getByText("Linear equations", { exact: false }).first()).toBeVisible();
  await expect(page.getByText("Linear Equations and Inequalities")).toHaveCount(0);
});
