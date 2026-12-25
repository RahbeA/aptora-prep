import { expect, test, type Request } from "@playwright/test";
import { login } from "./helpers";

// S1: a student can pick the Kentucky state ACT preset in onboarding. It's stored by month only, so nothing shows a
// day count for it. Needs Django with seed_demo_students (dx1.known is an onboarded ACT student).
const KY = "Kentucky state ACT, March 2027 (TBC)";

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

test("a Both student who sets up the SAT and then picks ACT first can finish", async ({ page }) => {
  test.setTimeout(120_000);
  await login(page, "dx1.lead@aptora.test");
  await page.goto("/app/onboarding?step=2");
  const date = page.getByLabel("Test date");
  await expect(date).toBeVisible({ timeout: 60_000 });
  // Step 2 saves a SAT target and a SAT national date.
  const satDay = await date.locator("option").nth(1).getAttribute("value");
  await date.selectOption(satDay!);
  await expect(page.getByText("1400", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Continue" }).click();
  await expect(page.getByText("Step 3 of 4")).toBeVisible();
  // The step is in the URL, so a reload stays on it and the browser's back button goes one step back.
  await expect(page).toHaveURL(/step=3/);
  await page.reload();
  await expect(page.getByText("Step 3 of 4")).toBeVisible({ timeout: 60_000 });
  await page.goBack();
  await expect(page.getByText("Step 2 of 4")).toBeVisible();
  await page.goForward();
  await expect(page.getByText("Step 3 of 4")).toBeVisible();
  await page.getByRole("button", { name: "Continue" }).click();
  await expect(page.getByTestId("choose-first")).toBeVisible();

  // ACT first moves to the ACT calendar: the target, current score and date reset and step 2 shows again.
  await page.getByRole("button", { name: /ACT first/ }).click();
  await expect(page.getByText("Step 2 of 4")).toBeVisible();
  await expect(page.getByTestId("relead-note")).toContainText("ACT");
  await expect(page.getByText("28", { exact: true })).toBeVisible();
  await expect(date).toHaveValue("not_booked");
  await date.selectOption({ label: KY });
  await page.getByRole("button", { name: "Continue" }).click();
  await expect(page.getByText("Step 3 of 4")).toBeVisible();
  await page.getByRole("button", { name: "Continue" }).click();
  await expect(page.getByTestId("dx-intro")).toContainText("About 30 min");
  await expect(page.getByTestId("dx-intro")).not.toContainText("Science"); // Science stays "coming soon" on step 1 only
  await page.getByTestId("skip-dx").click();
  await expect(page).toHaveURL(/\/app\/dashboard/, { timeout: 60_000 });

  const profile = (await (await page.request.get("/api/learning/profile/")).json()).profile;
  expect(profile).toMatchObject({ exam: "both", lead_exam: "act", onboarded: true, target_score: 28, test_preset: "ky_state_2027", current_score: null });
});

test("a parent sees the Kentucky preset as TBC, with no day count, before the day is set", async ({ page }) => {
  test.setTimeout(120_000);
  const csrf = async () => (await page.context().cookies()).find((c) => c.name === "csrftoken")?.value ?? "";
  const post = async (url: string, data: object) =>
    page.request.post(url, { headers: { "X-CSRFToken": await csrf(), "Content-Type": "application/json" }, data });

  // The student is on the Kentucky preset, which has no announced day yet.
  await login(page, "dx1.lead@aptora.test");
  expect((await post("/api/learning/profile/", { exam: "both", lead_exam: "act", target_score: 28, test_preset: "ky_state_2027" })).ok()).toBe(true);

  // Parent invites, student accepts and shares goals.
  await page.context().clearCookies();
  await login(page, "dx1.parent@aptora.test");
  const links = (await (await page.request.get("/api/family/students/")).json()).links as { id: number; email: string; status: string }[];
  let link = links.find((l) => l.email === "dx1.lead@aptora.test");
  if (!link) link = (await (await post("/api/family/invites/", { name: "Lead", email: "dx1.lead@aptora.test" })).json()).link;
  if (link!.status !== "active") {
    await page.context().clearCookies();
    await login(page, "dx1.lead@aptora.test");
    const share = { time: true, progress: true, tests: true, goals: true, attention: true };
    expect((await post(`/api/family/parents/${link!.id}/accept/`, { share })).ok()).toBe(true);
    await page.context().clearCookies();
    await login(page, "dx1.parent@aptora.test");
  }

  await page.goto("/parent/dashboard");
  const line = page.getByTestId("parent-preset");
  await expect(line).toContainText("Kentucky state ACT, March 2027 (TBC)", { timeout: 60_000 });
  await expect(page.locator("main")).not.toContainText(/\d+\s*days? away/);
});

test("a Kentucky student can save the profile form without losing the preset", async ({ page }) => {
  const csrf = async () => (await page.context().cookies()).find((c) => c.name === "csrftoken")?.value ?? "";
  await login(page, "dx1.ky@aptora.test");
  const set = await page.request.post("/api/learning/profile/", {
    headers: { "X-CSRFToken": await csrf(), "Content-Type": "application/json" },
    data: { exam: "act", target_score: 28, daily_minutes: 15, test_preset: "ky_state_2027" },
  });
  expect(set.ok()).toBe(true);

  await page.goto("/app/profile"); // the study goal form (Account.tsx) that the Settings tabs link to
  const dateSelect = page.getByTestId("settings-test-date");
  await expect(dateSelect).toHaveValue("ky_state_2027");
  await expect(dateSelect.locator("option:checked")).toHaveText("Kentucky state ACT, March 2027 (TBC)");
  await page.getByLabel("Daily goal").selectOption("45");
  await page.getByRole("button", { name: "Save changes" }).click();
  await expect(page.getByText("Changes saved")).toBeVisible();

  const p = (await (await page.request.get("/api/learning/profile/")).json()).profile;
  expect([p.test_preset, p.daily_minutes, p.test_date]).toEqual(["ky_state_2027", 45, null]);
});
