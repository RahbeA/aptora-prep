import fs from "node:fs";
import path from "node:path";
import { expect, test, type Page } from "@playwright/test";
import { answerModule, debug, login, noSideScroll, submitModule } from "./helpers";

// W-nextup-wire: a seeded weak student sits ACT-DX1, then the results page links each likely priority into the
// plan, and the home hub shows the next-up card (with its reason) and Today's plan from the live knowledge model.
// Every link opens a real page. Needs Django with content loaded, ACT-DX1 loaded and seed_demo_students (as act-dx).
const ROOT = path.resolve(process.cwd(), "..");
const EXAMPLE = Object.fromEntries(
  (JSON.parse(fs.readFileSync(path.join(ROOT, "backend/learning/content/act/diagnostic/example_responses.json"), "utf8"))
    .responses as { item: string; choice: number | null; guessed?: boolean }[]).map((r) => [r.item, r]),
);
const EMAIL = "dx1.weak@aptora.test";
const NOT_FOUND = /We couldn't find that page|These results don't exist|Couldn't load/;

async function sitExample(page: Page) {
  await page.goto("/app/act-diagnostic");
  const deadline = Date.now() + 180_000;
  while (Date.now() < deadline && !page.url().includes("/results/")) {
    const startSection = page.getByTestId("start-section");
    if (await startSection.isVisible().catch(() => false)) await startSection.click();
    const cont = page.getByRole("button", { name: "Continue" });
    if (await cont.isVisible().catch(() => false)) await cont.click();
    if (await page.getByTestId("skip-science").isVisible().catch(() => false)) {
      await page.getByTestId("skip-science").click();
      await page.waitForURL(/results/, { timeout: 20_000 });
      break;
    }
    if ((await page.getByTestId("submit-module").isVisible().catch(() => false)) || (await page.getByTestId("next-q").isVisible().catch(() => false))) {
      await debug(page, "answers");
      await answerModule(page, EMAIL, "example", EXAMPLE, "api");
      await submitModule(page);
      continue;
    }
    await page.waitForTimeout(300);
  }
  await expect(page).toHaveURL(/\/results\/\d+/);
}

/** Opens each href in turn and checks it's a real app page (no not-found, no error state). */
async function opensRealPages(page: Page, hrefs: string[]) {
  expect(hrefs.length).toBeGreaterThan(0);
  for (const href of hrefs) {
    expect(href, "an app page").toMatch(/^\/app\//);
    await page.goto(href);
    await expect(page.locator("main")).toBeVisible({ timeout: 60_000 });
    await page.waitForLoadState("networkidle");
    await expect(page.getByText(NOT_FOUND)).toHaveCount(0);
  }
}

const hrefsOf = (page: Page, testId: string) =>
  page.getByTestId(testId).evaluateAll((as) => as.map((a) => a.getAttribute("href") ?? ""));

test.describe.serial("next-up and plan v1", () => {
  test("ACT-DX1 results link the priorities into the plan", async ({ page }) => {
    test.setTimeout(300_000);
    await page.setViewportSize({ width: 1280, height: 900 });
    await login(page, EMAIL, true);
    await sitExample(page);
    await expect(page.getByTestId("priorities")).toContainText("Key ideas and details");
    const start = page.getByTestId("start-plan").first();
    await expect(start).toBeVisible();
    await expect(start).toHaveText("Start my plan");
    const links = await hrefsOf(page, "priority-link");
    await opensRealPages(page, [...links, (await start.getAttribute("href"))!]);
  });

  for (const width of [1280, 375]) {
    test(`the home hub shows the next-up card and plan at ${width}px`, async ({ page }) => {
      test.setTimeout(180_000);
      await page.setViewportSize({ width, height: 900 });
      await login(page, EMAIL);
      await page.goto("/app/dashboard");
      const card = page.getByTestId("next-card");
      await expect(card).toBeVisible({ timeout: 60_000 });
      await expect(card).toHaveAttribute("data-next-up", /.+/);
      const reason = page.getByTestId("next-up-reason");
      await expect(reason).toBeVisible();
      await expect(reason).toHaveText(/^Why this: .+\.$/);
      const plan = page.getByTestId("todays-plan");
      await expect(plan).toHaveAttribute("data-source", "v1"); // plan v1 is on by default
      // The hero's item is shown once: the list holds the steps after it, or says the hero is the whole plan.
      await expect(page.getByTestId("plan-item").or(page.getByTestId("plan-one-step")).first()).toBeVisible();
      // The hero's "why" sentence is said once: no plan row repeats it.
      const why = (await reason.innerText()).replace(/^Why this:\s*/, "");
      await expect(plan).not.toContainText(why);
      await expect(page.locator("main .btn-primary")).toHaveCount(1);
      if (width === 375) {
        await noSideScroll(page);
        await expect(page.getByTestId("next-up-cta")).toBeInViewport({ ratio: 0.5 }).catch(async () => {
          await page.getByTestId("next-up-cta").scrollIntoViewIfNeeded();
          await expect(page.getByTestId("next-up-cta")).toBeVisible();
        });
      }
      const hrefs = [(await page.getByTestId("next-up-cta").getAttribute("href"))!, ...(await hrefsOf(page, "plan-item"))];
      await opensRealPages(page, [...new Set(hrefs)]);
    });
  }
});
