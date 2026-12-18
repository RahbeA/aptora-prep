/**
 * T1 practice-test runner: start a section test on form A01, answer three questions, submit, see the score.
 * Needs the demo accounts and A01 (`load_act_forms`, `seed_demo_students`), as in CI's Playwright job.
 */
import { expect, test } from "@playwright/test";
import { login } from "./helpers";

const EMAIL = process.env.E2E_RUNNER_EMAIL || "dx1.rusher@aptora.test";

test("ACT runner: a Math section start to score", async ({ page }) => {
  test.setTimeout(120_000);
  await login(page, EMAIL);
  await page.goto("/app/act-tests");
  const card = page.getByTestId("act-form-A01");
  await expect(card).toBeVisible();
  const resume = card.getByRole("link", { name: /Resume Math/ });
  const fresh = card.getByRole("button", { name: /Start the Math section test/ });
  await expect(resume.or(fresh)).toBeVisible();
  await ((await resume.isVisible()) ? resume : fresh).click();
  await expect(page).toHaveURL(/\/app\/act-test\/\d+$/);

  // A new sitting opens on the section intro; a resumed one goes straight to the questions.
  const start = page.getByTestId("start-section");
  await expect(start.or(page.getByTestId("question-number"))).toBeVisible();
  if (await start.isVisible()) await start.click();
  await expect(page.getByTestId("timer")).toBeVisible();

  for (let n = 0; n < 3; n++) {
    await expect(page.getByTestId("question-number")).toContainText(`Question ${n + 1} of`);
    const choice = page.getByRole("radiogroup", { name: "Answer" }).getByRole("radio").first();
    await choice.click();
    await expect(choice).toHaveAttribute("aria-checked", "true");
    await page.getByTestId("next-q").click();
  }
  // The navigator shows the three answers.
  await expect(page.getByTestId("navigator").getByRole("button", { name: /, answered/ })).toHaveCount(3);

  await page.getByTestId("submit-section").click();
  await expect(page.getByTestId("review-blank")).toBeVisible();
  await page.getByTestId("confirm-submit").click();
  await expect(page).toHaveURL(/\/app\/act-test\/\d+\/results$/, { timeout: 30_000 });
  await expect(page.getByTestId("act-test-score")).toContainText("Practice test A01");
  await expect(page.getByTestId("act-test-score")).toContainText(/Math section/);
});
