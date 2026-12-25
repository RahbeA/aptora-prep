import { expect, test } from "@playwright/test";

// P2 draft: /kentucky exists but isn't linked, says TBC for the date, never counts down, and is noindex.
test("the Kentucky draft page is unlinked, noindex and says TBC", async ({ page }) => {
  await page.goto("/kentucky");
  await expect(page.getByRole("heading", { level: 1, name: "Get ready for the state ACT." })).toBeVisible({ timeout: 60_000 });
  await expect(page).toHaveTitle("Kentucky state ACT | Aptora");
  await expect(page.locator('meta[name="robots"][content="noindex"]')).toHaveCount(1);
  const main = page.locator("main");
  await expect(main).toContainText("March 2027 (TBC)");
  await expect(main).not.toContainText(/\d+\s*days?\b/);
  await expect(main).toContainText("Science course isn't ready yet");
  await expect(page.locator('a[href="/kentucky"]')).toHaveCount(0);
  await page.goto("/");
  await expect(page.locator('a[href="/kentucky"]')).toHaveCount(0);
});
