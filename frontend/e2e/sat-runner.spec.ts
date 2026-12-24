/**
 * SAT practice tests: a Math section test on S99 from the catalog to the score report, through both modules.
 * Needs a DEBUG backend with the demo accounts and the sample form (`seed_demo_students`, `load_sat_forms --sample`).
 * Runs at the desktop size (chromium) and on a 1366x768 Chromebook screen (chromebook).
 */
import { expect, test } from "@playwright/test";
import { login, noSideScroll } from "./helpers";

const EMAIL = process.env.E2E_SAT_EMAIL || "dx1.satrunner@aptora.test";

test("SAT runner: a Math section, module 1 to module 2 to the score report", async ({ page }, info) => {
  test.setTimeout(180_000);
  if (info.project.name.startsWith("chromebook")) expect(page.viewportSize()).toEqual({ width: 1366, height: 768 });
  await login(page, EMAIL);
  await page.goto("/app/sat-tests");
  const card = page.getByTestId("sat-form-S99");
  await expect(card).toBeVisible();
  await expect(card).toContainText("2 hr 14 min · 98 questions");
  const resume = card.getByRole("link", { name: /Resume Math/ });
  const fresh = card.getByRole("button", { name: /Start the Math section test/ });
  await expect(resume.or(fresh)).toBeVisible();
  await ((await resume.isVisible()) ? resume : fresh).click();
  await expect(page).toHaveURL(/\/app\/sat-test\/\d+$/);

  // Finish whatever module a resumed sitting is on until module 1's intro or questions show.
  const start = page.getByTestId("start-module");
  await expect(start.or(page.getByTestId("question-number"))).toBeVisible();
  if (await start.isVisible()) {
    await expect(page.getByRole("heading", { level: 1 })).toContainText("Math, module");
    await start.click();
  }
  await expect(page.getByTestId("timer")).toBeVisible();
  await noSideScroll(page);

  // The reference sheet and the calculator are on Math.
  await page.getByTestId("reference-open").click();
  await expect(page.getByTestId("reference-sheet")).toContainText("Pythagorean theorem");
  await page.getByRole("button", { name: "Close" }).click();
  await expect(page.getByTestId("reference-sheet")).toBeHidden();

  const module1 = (await page.getByRole("banner").textContent())?.includes("module 1");
  // Question 1 is multiple choice; question 2 is a student-produced response.
  await expect(page.getByTestId("question-number")).toContainText("Question 1 of 22");
  const choice = page.getByRole("radiogroup", { name: "Answer" }).getByRole("radio").first();
  await choice.click();
  await expect(choice).toHaveAttribute("aria-checked", "true");
  await page.getByTestId("flag").click();
  await page.getByTestId("next-q").click();
  await expect(page.getByTestId("question-number")).toContainText("Question 2 of 22");
  // The box takes 5 characters (6 with a minus sign): a sixth positive character is dropped.
  await page.getByTestId("spr-input").fill("150000");
  await expect(page.getByTestId("spr-input")).toHaveValue("15000");
  await page.getByTestId("spr-input").fill("15");
  await page.getByTestId("next-q").click();
  await expect(page.getByTestId("navigator").getByRole("button", { name: /, answered/ })).toHaveCount(2);
  await expect(page.getByTestId("navigator").getByRole("button", { name: /flagged/ })).toHaveCount(1);
  // A reload keeps the answers (autosave) and the clock.
  await page.reload();
  await expect(page.getByTestId("navigator").getByRole("button", { name: /, answered/ })).toHaveCount(2);

  for (const step of module1 ? [1, 2] : [2]) {
    await page.getByTestId("submit-module").click();
    await expect(page.getByTestId("review-blank")).toBeVisible();
    await page.getByTestId("confirm-submit").click();
    if (step === 1) {
      await expect(page.getByTestId("module-transition")).toContainText("Math, module 1 submitted.");
      await expect(page.getByRole("heading", { level: 1 })).toContainText("Math, module 2");
      await page.getByTestId("start-module").click();
      await expect(page.getByTestId("question-number")).toContainText("Question 1 of 22");
    }
  }

  await expect(page).toHaveURL(/\/app\/sat-test\/\d+\/results$/, { timeout: 30_000 });
  const score = page.getByTestId("sat-test-score");
  await expect(score).toContainText("Practice test S99");
  await expect(score).toContainText("Math section");
  await expect(page.getByTestId("estimated")).toBeVisible();
  await expect(page.getByTestId("sat-test-sections")).toContainText("of 44");
  await page.getByTestId("filter-all").click();
  const first = page.getByTestId("review-math-m1-q1");
  await first.locator("summary").click();
  await expect(first).toContainText("Why:");
  await noSideScroll(page);
});
