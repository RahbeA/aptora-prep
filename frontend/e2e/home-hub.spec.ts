import { expect, test } from "@playwright/test";
import { bossUnit } from "../src/games/bossUnits.ts";
import { login } from "./helpers";

// S2: the dashboard shows a daily goal ring and a link to Actillion. Needs Django with seed_demo_students.
for (const width of [1280, 375]) {
  test(`dashboard home hub at ${width}`, async ({ page }) => {
    test.setTimeout(120_000); // the dev server compiles the app chunks on first load
    await page.setViewportSize({ width, height: 900 });
    await login(page, "dx1.strong@aptora.test");
    await page.goto("/app/dashboard");
    const ring = page.getByTestId("goal-ring-card");
    await expect(ring).toBeVisible({ timeout: 60_000 });
    await expect(ring.getByRole("img", { name: /of \d+ minutes today/ })).toBeVisible();
    await expect(ring).toHaveAttribute("href", "/app/goals");
    const actillion = page.getByTestId("actillion-card");
    await expect(actillion).toBeVisible();
    await expect(actillion).toHaveAttribute("href", "/actillion");
    await actillion.click();
    await expect(page).toHaveURL(/\/actillion$/);
  });
}

// Tonight's merges (#37): the launch games lead the catalog, and a U04 Boss Level review plays through and posts results.
const LAUNCH_GAMES = ["a-or-b", "beat-ace", "kart-race"]; // LAUNCH_PLAN §1.6: A or B, Beat Ace and the racing game

test("the games catalog lists the launch games first", async ({ page }) => {
  test.setTimeout(120_000);
  await login(page, "dx1.known@aptora.test");
  await page.goto("/app/games");
  const cards = page.locator('main a[href^="/app/games/"]:not([href*="daily=1"])');
  await expect(cards.first()).toBeVisible({ timeout: 60_000 });
  const slugs = (await cards.evaluateAll((as) => as.map((a) => a.getAttribute("href")!.replace("/app/games/", "")))).filter((s) => !s.includes("?"));
  // Today's daily game has the big card and is left out of the grid, and a student's weaker subject is listed first,
  // so: every other launch game is there, and games of one subject keep the catalog order (Beat Ace before Kart Race).
  const daily = (await page.locator('main a[href*="daily=1"]').getAttribute("href"))!.replace("/app/games/", "").split("?")[0];
  expect(slugs).not.toContain(daily);
  const launch = slugs.filter((s) => LAUNCH_GAMES.includes(s));
  expect([...launch].sort()).toEqual(LAUNCH_GAMES.filter((s) => s !== daily).sort());
  if (launch.includes("beat-ace") && launch.includes("kart-race")) expect(launch.indexOf("beat-ace")).toBeLessThan(launch.indexOf("kart-race"));
});

test("a U04 Boss Level review plays through and posts its round and skill results", async ({ page }) => {
  test.setTimeout(180_000);
  const u4 = bossUnit("BOTH-MATH-U04")!;
  const answers = new Map([...u4.questions, u4.final].map((q) => [q.text.replace(/\s+/g, " ").trim(), q.answer]));
  await login(page, "dx1.known@aptora.test");
  await page.goto("/app/games/boss-level?unit=BOTH-MATH-U04");
  await expect(page.getByText("Expressions, Exponents and Polynomials review")).toBeVisible({ timeout: 60_000 });

  const round = page.waitForResponse((r) => r.url().includes("/api/learning/games/boss-level/rounds/") && r.request().method() === "POST");
  const events = page.waitForRequest((r) => r.url().includes("/api/knowledge/events/") && r.method() === "POST");
  for (let i = 0; i < 6; i++) {
    const text = (await page.locator("main h1").innerText()).replace(/\s+/g, " ").trim();
    const answer = answers.get(text);
    expect(answer, `question is from the U04 pool: ${text}`).not.toBeUndefined();
    await page.locator("main button[aria-pressed]").nth(answer!).click();
    if (i < 5) await page.getByRole("button", { name: "Next question" }).click();
  }
  await expect(page.getByRole("heading", { name: "You beat the Sign Snatcher" })).toBeVisible();

  expect((await round).ok()).toBe(true);
  const req = await events;
  const body = req.postDataJSON() as { game: string; results: { skill: string; correct: boolean }[] };
  expect(body.game).toBe("boss-level");
  expect(body.results).toHaveLength(6);
  for (const r of body.results) {
    expect(r.correct).toBe(true);
    expect(r.skill.startsWith("BOTH-MATH-U04-"), r.skill).toBe(true);
  }
  expect((await req.response())?.status()).toBe(201);
});

// P1d: Ask Ace is off for launch (FEATURE_TUTOR unset). No nav entry, and the tutor page is not found.
test("Ask Ace is hidden at launch", async ({ page }) => {
  test.setTimeout(120_000);
  await page.setViewportSize({ width: 1280, height: 900 });
  await login(page, "dx1.strong@aptora.test");
  await page.goto("/app/dashboard");
  await expect(page.getByRole("link", { name: "Practice" }).first()).toBeVisible({ timeout: 60_000 });
  await expect(page.getByRole("link", { name: /Ask Ace/ })).toHaveCount(0);
  await page.goto("/app/tutor");
  // P1e: inside the app a signed-in student gets the in-app not-found, without the public header.
  await expect(page.getByRole("heading", { name: "We couldn't find that page." })).toBeVisible({ timeout: 60_000 });
  await expect(page.getByRole("link", { name: "Back to dashboard" })).toHaveAttribute("href", "/app/dashboard");
  await expect(page.getByRole("link", { name: "Log in" })).toHaveCount(0);
  await expect(page).not.toHaveTitle(/Ask Ace/);
  await page.goto("/app/tutor/1");
  await expect(page).not.toHaveTitle(/Ask Ace/);
  // No-results search offers no Ask Ace link.
  await page.goto("/app/search?q=zzqxv");
  await expect(page.getByText(/Try a skill name/)).toBeVisible({ timeout: 60_000 });
  await expect(page.getByRole("link", { name: /ask Ace/i })).toHaveCount(0);
  // The server agrees: the tutor API is off.
  expect((await page.request.get("/api/learning/tutor/")).status()).toBe(404);
});

// P1e: /app goes to the dashboard; an unknown app URL keeps the public 404 when signed out.
test("/app redirects to the dashboard, and app 404s depend on sign-in", async ({ page }) => {
  test.setTimeout(120_000);
  await page.goto("/app/no-such-page");
  await expect(page.getByRole("heading", { name: "This page skipped the test." })).toBeVisible({ timeout: 60_000 });
  await login(page, "dx1.strong@aptora.test");
  await page.goto("/app");
  await expect(page).toHaveURL(/\/app\/dashboard$/, { timeout: 60_000 });
  await page.goto("/app/skills/no-such-skill");
  await expect(page.getByTestId("app-not-found")).toBeVisible({ timeout: 60_000 });
  await expect(page.getByRole("link", { name: "Join the waitlist" })).toHaveCount(0);
});
