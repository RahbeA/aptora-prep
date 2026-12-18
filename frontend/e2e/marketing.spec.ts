import { expect, test, type Page } from "@playwright/test";

// Launch pricing and copy on the public pages (P1). No backend needed.
const KY = "Every Kentucky public junior takes the ACT in March 2027";
const pages = ["/", "/pricing", "/preview/home", "/faq", "/parents", "/about", "/act", "/sat"];
// Claims that were on these pages and don't match the code (P1, P1b).
const falseClaims =
  /AI tutor|tutor conversations|hint at a time|Family|Premium|free trial of|7-day|carry (your )?mastery|count toward both|first unit of every course|20 practice questions|second example|188|3,400|2,800|retake section tests|is on track|next week's plan|Aptora username|Most students choose|refund/i;

/** The banner must be the topmost element where its text sits, not hidden under the fixed header. */
async function expectBannerUncovered(page: Page) {
  const text = page.getByText(KY);
  await expect(text).toBeVisible();
  const box = await text.boundingBox();
  if (!box) throw new Error("banner has no box");
  const headerBox = await page.locator("header").first().boundingBox();
  // Above the header (landing, sticky nav in flow) or below it (fixed SiteNav), never overlapping.
  if (headerBox) expect(box.y >= headerBox.y + headerBox.height - 1 || box.y + box.height <= headerBox.y + 1).toBe(true);
  const onTop = await page.evaluate(
    ({ x, y, ky }) => document.elementFromPoint(x, y)?.closest("aside")?.textContent?.includes(ky) ?? false,
    { x: box.x + box.width / 2, y: box.y + box.height / 2, ky: KY },
  );
  expect(onTop).toBe(true);
}

for (const width of [1280, 375]) {
  test.describe(`marketing at ${width}`, () => {
    test.use({ viewport: { width, height: 800 } });

    for (const path of pages) {
      test(`${path} has no false claims, old prices or pay links`, async ({ page }) => {
        await page.goto(path);
        const body = page.locator("body");
        await expect(body).not.toContainText(/\$19|\$29/);
        await expect(body).not.toContainText(falseClaims);
        // Payments aren't live: no link offers to pay or start a trial.
        await expect(body.getByRole("link", { name: /trial|buy|subscribe|upgrade|pay/i })).toHaveCount(0);
      });
    }

    test("/pricing shows Free and Pro $25 and the Founding 100", async ({ page }) => {
      await page.goto("/pricing");
      await expect(page.getByRole("heading", { level: 2, name: "Free", exact: true })).toBeVisible();
      await expect(page.getByRole("heading", { level: 2, name: "Pro", exact: true })).toBeVisible();
      await expect(page.locator("main")).toContainText("$25 / month");
      await expect(page.getByText(/The first 100 people on the waitlist get Pro free, for good, while spots remain/)).toBeVisible();
    });

    test("waitlist landing has an uncovered Kentucky banner and pricing", async ({ page }) => {
      await page.goto("/");
      await expectBannerUncovered(page);
      await expect(page.locator("#pricing")).toContainText("$25");
    });

    test("preview home has an uncovered Kentucky banner and no placeholder claims", async ({ page }) => {
      await page.goto("/preview/home");
      await expectBannerUncovered(page);
      await expect(page.locator("body")).not.toContainText(/early pilot|Placeholder quotes|Earn a freeze|AI tutor|Slope Shot|counts toward mastery/);
      await expect(page.locator("#pricing")).toContainText("$25");
    });
  });
}
