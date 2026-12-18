import { expect, test } from "@playwright/test";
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

// P1d: Ask Ace is off for launch (FEATURE_TUTOR unset). No nav entry, and the tutor page is not found.
test("Ask Ace is hidden at launch", async ({ page }) => {
  test.setTimeout(120_000);
  await page.setViewportSize({ width: 1280, height: 900 });
  await login(page, "dx1.strong@aptora.test");
  await page.goto("/app/dashboard");
  await expect(page.getByRole("link", { name: "Practice" }).first()).toBeVisible({ timeout: 60_000 });
  await expect(page.getByRole("link", { name: /Ask Ace/ })).toHaveCount(0);
  await page.goto("/app/tutor");
  await expect(page.getByRole("heading", { name: "This page skipped the test." })).toBeVisible({ timeout: 60_000 });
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
