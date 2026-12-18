import { expect, test } from "@playwright/test";

// Launch pricing and copy on the public pages (P1). No backend needed.
const KY = "Every Kentucky public junior takes the ACT in March 2027";

for (const width of [1280, 375]) {
  test.describe(`marketing at ${width}`, () => {
    test.use({ viewport: { width, height: 800 } });

    test("/pricing shows Free and Pro $25 with no trial or Family plan", async ({ page }) => {
      await page.goto("/pricing");
      await expect(page.getByRole("heading", { level: 2, name: "Free", exact: true })).toBeVisible();
      await expect(page.getByRole("heading", { level: 2, name: "Pro", exact: true })).toBeVisible();
      const main = page.locator("main");
      await expect(main).toContainText("$25 / month");
      await expect(page.getByText("The first 100 people on the waitlist get Pro free, for good.")).toBeVisible();
      await expect(main).not.toContainText(/7-day|free trial of|Premium|Family|\$19|\$29/);
      // Payments aren't live: no button offers to pay or start a trial.
      await expect(main.getByRole("link", { name: /trial|buy|subscribe|upgrade|pay/i })).toHaveCount(0);
    });

    test("waitlist landing has the Kentucky banner and pricing", async ({ page }) => {
      await page.goto("/");
      await expect(page.getByText(KY)).toBeVisible();
      await expect(page.locator("#pricing")).toContainText("$25");
    });

    test("preview home has the Kentucky banner and no placeholder claims", async ({ page }) => {
      await page.goto("/preview/home");
      await expect(page.getByText(KY)).toBeVisible();
      const body = page.locator("body");
      await expect(body).not.toContainText(/early pilot|Placeholder quotes|Earn a freeze|AI tutor|Slope Shot|counts toward mastery/);
      await expect(page.locator("#pricing")).toContainText("$25");
    });
  });
}
