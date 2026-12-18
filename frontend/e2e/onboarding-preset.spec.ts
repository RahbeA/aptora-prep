import { expect, test, type Request } from "@playwright/test";
import { login } from "./helpers";

// S1: a student can pick the Kentucky state ACT preset in onboarding. It's stored by month only, so nothing shows a
// day count for it. Needs Django with seed_demo_students (dx1.known is an onboarded ACT student).
const KY = "Kentucky state ACT, March 2027 (exact date TBC)";

test("an ACT student picks the Kentucky preset, with an optional current score and school", async ({ page }) => {
  test.setTimeout(120_000);
  await login(page, "dx1.known@aptora.test");
  await page.goto("/app/onboarding?step=2");
  const date = page.getByLabel("Test date");
  await expect(date).toBeVisible({ timeout: 60_000 });
  await expect(date.locator("option", { hasText: "Not booked yet" })).toHaveCount(1);
  await date.selectOption({ label: KY });
  const note = page.getByTestId("preset-note");
  await expect(note).toContainText("exact day once it's announced");
  await expect(note).not.toContainText(/\d+\s*days?\b/);
  await page.getByLabel(/Current score/).fill("21");
  await page.getByLabel(/School/).fill("Lafayette High School");

  const step = page.waitForRequest((r: Request) => r.url().endsWith("/api/events/") && r.method() === "POST");
  await page.getByRole("button", { name: "Continue" }).click();
  await expect(page.getByText("Step 3 of 4")).toBeVisible();
  const event = (await step).postDataJSON() as { name: string; props: Record<string, unknown> };
  expect(event.name).toBe("onboarding_step");
  expect(event.props).toMatchObject({ step: 2, exam: "act", test_preset: "ky_state_2027", has_current_score: true, has_school: true });
  expect(JSON.stringify(event.props)).not.toContain("Lafayette");

  const profile = (await (await page.request.get("/api/learning/profile/")).json()).profile;
  expect(profile).toMatchObject({ test_preset: "ky_state_2027", test_date: null, current_score: 21, school: "Lafayette High School" });

  await page.goto("/app/dashboard");
  const card = page.getByTestId("preset-card");
  await expect(card).toContainText(KY, { timeout: 60_000 });
  await expect(card).not.toContainText(/\d+\s*days?\b/);
  await expect(page.locator("main")).not.toContainText(/days? until your/);
});

test("the Kentucky preset is only offered for the ACT", async ({ page }) => {
  test.setTimeout(120_000);
  await login(page, "dx1.sat@aptora.test");
  await page.goto("/app/onboarding?step=2");
  await expect(page.getByLabel("Test date")).toBeVisible({ timeout: 60_000 });
  await expect(page.getByLabel("Test date").locator("option", { hasText: "Kentucky" })).toHaveCount(0);
});
