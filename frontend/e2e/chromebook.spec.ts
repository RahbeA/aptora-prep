/**
 * T8: the screens of the ACT practice-test runner and ACT-DX1 at a Chromebook's 1366x768, checked for sideways
 * scrolling and for the controls a student needs being on screen without scrolling the page.
 * Run with `--project=chromebook` (or `chromebook-chrome`). Needs the demo accounts, A01 and ACT-DX1 loaded.
 */
import { expect, test, type Locator, type Page } from "@playwright/test";
import { login, noSideScroll } from "./helpers";

test.describe.configure({ mode: "serial" });

// Every check here is about a 1366x768 screen; fail fast if a project runs it at another size.
test.beforeEach(({ page }) => {
  expect(page.viewportSize(), "run with --project=chromebook or chromebook-chrome").toEqual({ width: 1366, height: 768 });
});

/** Fully inside the 1366x768 window (no page scroll needed to reach it). */
async function onScreen(loc: Locator) {
  await expect(loc).toBeVisible();
  const box = await loc.boundingBox();
  const vp = loc.page().viewportSize()!;
  expect(box, "has a box").not.toBeNull();
  expect(box!.x).toBeGreaterThanOrEqual(0);
  expect(box!.y).toBeGreaterThanOrEqual(0);
  expect(box!.x + box!.width).toBeLessThanOrEqual(vp.width);
  expect(box!.y + box!.height).toBeLessThanOrEqual(vp.height);
}

async function startOrResume(page: Page, section: string) {
  await page.goto("/app/act-tests");
  const card = page.getByTestId("act-form-A01");
  const resume = card.getByRole("link", { name: new RegExp(`Resume ${section}`) });
  const fresh = card.getByRole("button", { name: new RegExp(`Start the ${section} section test`) });
  await expect(resume.or(fresh)).toBeVisible();
  await noSideScroll(page);
  await ((await resume.isVisible()) ? resume : fresh).click();
  const start = page.getByTestId("start-section");
  await expect(start.or(page.getByTestId("question-number"))).toBeVisible();
  if (await start.isVisible()) {
    await noSideScroll(page);
    await onScreen(start);
    await start.click();
  }
  await expect(page.getByTestId("question-number")).toBeVisible();
}

test("runner: Reading (passage beside the question) from start to score report", async ({ page }) => {
  await login(page, "dx1.strong@aptora.test");
  await startOrResume(page, "Reading");
  // Passage and question side by side, with the timer, navigator, choices and footer on screen.
  await noSideScroll(page);
  for (const id of ["timer", "navigator", "submit-section", "next-q"]) await onScreen(page.getByTestId(id));
  await onScreen(page.getByRole("radiogroup", { name: "Answer" }).getByRole("radio").first());
  // Every Reading question has a passage, and Chromium has CSS highlights, so the highlighter is always there.
  await expect(page.getByTestId("passage")).toBeVisible();
  await onScreen(page.getByTestId("highlight"));
  // The next 3 questions still fit sideways.
  for (let n = 0; n < 3; n++) {
    await page.getByRole("radiogroup", { name: "Answer" }).getByRole("radio").first().click();
    await page.getByTestId("next-q").click();
    await noSideScroll(page);
  }
  await page.getByTestId("submit-section").click();
  await onScreen(page.getByTestId("confirm-submit"));
  await noSideScroll(page);
  await page.getByTestId("confirm-submit").click();
  await expect(page).toHaveURL(/\/results$/, { timeout: 30_000 });
  await expect(page.getByTestId("act-test-score")).toBeVisible();
  // The section results table, the whole report here, fits sideways. (Practice-test results have no review
  // rows; the opened review passage is checked on the ACT-DX1 results in act-dx.spec.ts.)
  await expect(page.getByRole("row", { name: /Reading/ })).toBeVisible();
  await noSideScroll(page);
});

test("runner: Math section question view", async ({ page }) => {
  await login(page, "dx1.strong@aptora.test");
  await startOrResume(page, "Math");
  await noSideScroll(page);
  for (const id of ["timer", "navigator", "submit-section", "next-q"]) await onScreen(page.getByTestId(id));
  await onScreen(page.getByRole("radiogroup", { name: "Answer" }).getByRole("radio").first());
});

test("ACT-DX1: English module with its passage, and the submit dialog", async ({ page }) => {
  await login(page, "dx1.strong@aptora.test", true);
  await page.goto("/app/act-diagnostic");
  const start = page.getByTestId("start-section");
  await expect(start).toBeVisible();
  await noSideScroll(page);
  await onScreen(start);
  await start.click();
  await expect(page.getByTestId("timer")).toBeVisible();
  await noSideScroll(page);
  for (const id of ["timer", "navigator", "submit-module"]) await onScreen(page.getByTestId(id));
  await onScreen(page.getByRole("radiogroup", { name: "Answer" }).getByRole("radio").first());
  await page.getByTestId("submit-module").click();
  await onScreen(page.getByTestId("confirm-submit"));
  await noSideScroll(page);
});
