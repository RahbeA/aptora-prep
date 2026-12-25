/**
 * The ACT and SAT test runners on a phone (375px): the question grid folds into a "Question n of N" button
 * that opens a sheet, the question sits right under the passage, and the passage can be hidden (remembered).
 * Needs the demo accounts, A01 and the sample SAT form (`load_act_forms`, `load_sat_forms --sample`, `seed_demo_students`).
 * Leaves its sittings in progress; a second run resumes them.
 */
import { expect, test, type Page } from "@playwright/test";
import { login, noSideScroll } from "./helpers";

test.use({ viewport: { width: 375, height: 812 } });

const ACT_EMAIL = process.env.E2E_RUNNER_EMAIL || "dx1.rusher@aptora.test";
const SAT_EMAIL = process.env.E2E_SAT_EMAIL || "dx1.satrunner@aptora.test";

/** Fully inside the 375x812 screen. */
async function onScreen(page: Page, testId: string) {
  const box = await page.getByTestId(testId).boundingBox();
  expect(box, testId).not.toBeNull();
  expect(box!.y, testId).toBeGreaterThanOrEqual(0);
  expect(box!.y + box!.height, testId).toBeLessThanOrEqual(812);
}

async function phoneRunner(page: Page, total: number) {
  const open = page.getByTestId("nav-open");
  await expect(open).toContainText(`of ${total}`);
  await noSideScroll(page);
  // The desktop grid is gone; the passage and the first choices share the first screen.
  await expect(page.getByTestId("navigator")).toBeHidden();
  await expect(page.getByTestId("test-passage")).toBeVisible();
  await onScreen(page, "test-passage");
  const passage = (await page.getByTestId("test-passage").boundingBox())!;
  const question = (await page.getByRole("region", { name: "Question" }).boundingBox())!;
  expect(question.y - (passage.y + passage.height)).toBeLessThan(24);
  expect(question.y).toBeLessThan(812 * 0.7);

  // The sheet: 44px buttons, closes on a choice and on Escape, focus back on the button.
  await open.click();
  const sheet = page.getByTestId("nav-sheet");
  await expect(sheet).toBeVisible();
  await expect(sheet.getByRole("button", { name: /^Question \d+,/ })).toHaveCount(total);
  const third = sheet.getByRole("button", { name: /^Question 3,/ });
  const size = (await third.boundingBox())!;
  expect(Math.min(size.width, size.height)).toBeGreaterThanOrEqual(44);
  await third.click();
  await expect(sheet).toBeHidden();
  await expect(open).toContainText(`Question 3 of ${total}`);
  await open.click();
  await expect(sheet.getByRole("button", { name: /^Question 3,/ })).toHaveAttribute("aria-current", "step");
  await page.keyboard.press("Escape");
  await expect(sheet).toBeHidden();
  await expect(open).toBeFocused();

  // Hiding the passage is remembered across a reload; the place is too.
  const toggle = page.getByTestId("passage-toggle");
  await expect(toggle).toHaveAttribute("aria-expanded", "true");
  await toggle.click();
  await expect(toggle).toHaveText(/Show passage/);
  await expect(page.getByTestId("test-passage")).toBeHidden();
  await page.reload();
  await expect(page.getByTestId("nav-open")).toContainText(`Question 3 of ${total}`);
  await expect(page.getByTestId("passage-toggle")).toHaveAttribute("aria-expanded", "false");
  await expect(page.getByTestId("test-passage")).toBeHidden();
  await page.getByTestId("passage-toggle").click();
  await expect(page.getByTestId("test-passage")).toBeVisible();
  await onScreen(page, "test-passage");
}

test("ACT runner on a phone: question list in a sheet, passage beside the question", async ({ page }) => {
  test.setTimeout(120_000);
  await login(page, ACT_EMAIL);
  await page.goto("/app/act-tests");
  const card = page.getByTestId("act-form-A01");
  const resume = card.getByRole("link", { name: /Resume English/ });
  const fresh = card.getByRole("button", { name: /Start the English section test/ });
  await expect(resume.or(fresh)).toBeVisible();
  await ((await resume.isVisible()) ? resume : fresh).click();
  await expect(page).toHaveURL(/\/app\/act-test\/\d+$/);
  const start = page.getByTestId("start-section");
  await expect(start.or(page.getByTestId("nav-open"))).toBeVisible();
  if (await start.isVisible()) await start.click();
  await expect(page.getByTestId("timer")).toBeVisible();
  // A resumed sitting may have the passage hidden or be on another question: put it back.
  if ((await page.getByTestId("passage-toggle").getAttribute("aria-expanded")) === "false") await page.getByTestId("passage-toggle").click();
  await page.getByTestId("nav-open").click();
  await page.getByTestId("nav-sheet").getByRole("button", { name: /^Question 1,/ }).click();

  await phoneRunner(page, 50);
  // Question 3's underlined part is scrolled into view inside the passage panel.
  const mark = page.getByTestId("test-passage").locator('[data-q="3"]').first();
  await expect(mark).toBeInViewport();
});

test("SAT runner on a phone: question list in a sheet, passage beside the question", async ({ page }) => {
  test.setTimeout(120_000);
  await login(page, SAT_EMAIL);
  await page.goto("/app/sat-tests");
  const card = page.getByTestId("sat-form-S99");
  const resume = card.getByRole("link", { name: /Resume Reading and Writing/ });
  const fresh = card.getByRole("button", { name: /Start the Reading and Writing section test/ });
  await expect(resume.or(fresh)).toBeVisible();
  await ((await resume.isVisible()) ? resume : fresh).click();
  await expect(page).toHaveURL(/\/app\/sat-test\/\d+$/);
  const start = page.getByTestId("start-module");
  await expect(start.or(page.getByTestId("nav-open"))).toBeVisible();
  if (await start.isVisible()) await start.click();
  await expect(page.getByTestId("timer")).toBeVisible();
  if ((await page.getByTestId("passage-toggle").getAttribute("aria-expanded")) === "false") await page.getByTestId("passage-toggle").click();
  await page.getByTestId("nav-open").click();
  await page.getByTestId("nav-sheet").getByRole("button", { name: /^Question 1,/ }).click();

  await phoneRunner(page, 27);
});
