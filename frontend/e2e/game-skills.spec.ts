import { expect, test, type Request } from "@playwright/test";
import { GRAMMAR_RIGHT, GRAMMAR_WRONG } from "../src/games/quick.ts";
import { login } from "./helpers";

// C5: a finished game round sends per-skill results to the knowledge model. Needs Django with seed_demo_students.
// The payload is checked against the browser's request; the server's answer is checked once the knowledge
// endpoint is deployed (Lane 6). Until then it 404s, which the game must shrug off.
const WRONG_SKILLS = new Set(GRAMMAR_WRONG.map(([, skill]) => skill));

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
    const right = texts.findIndex((t) => GRAMMAR_RIGHT.some((r) => t.includes(r)));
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

  const res = await req.response();
  if (res?.status() === 404) test.info().annotations.push({ type: "note", description: "knowledge endpoint not deployed here; payload checked only" });
  else expect(res?.status()).toBe(201);
  // The game is done either way.
  await expect(page.getByRole("heading", { name: "Time’s up" })).toBeVisible();
});
