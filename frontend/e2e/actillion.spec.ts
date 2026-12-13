import { expect, test, type Page } from "@playwright/test";

/** A full keyboard-only run of today's sample puzzle, with screenshots of every screen. */
const shot = (page: Page, name: string) =>
  page.screenshot({ path: `test-results/screens/${test.info().project.name}-${name}.png` });

async function answer(page: Page, text: string) {
  const box = page.getByLabel("Your answer");
  await expect(box).toBeFocused({ timeout: 10_000 });
  await box.fill(text);
  await page.keyboard.press("Enter");
}

async function climb(page: Page, n: number, name: string) {
  const next = page.getByRole("button", { name: n === 7 ? /LAND/ : /CLIMB/ });
  await expect(next).toBeVisible({ timeout: 10_000 });
  await expect(next).toBeFocused();
  await shot(page, `reveal-${n}-${name}`);
  await page.keyboard.press("Enter");
}

test("play a full Actillion run", async ({ page, context }) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await context.grantPermissions(["clipboard-read", "clipboard-write"]);

  await page.goto("/actillion");
  const launch = page.getByRole("button", { name: /LAUNCH/ });
  await expect(launch).toBeVisible();
  await expect(page.getByText(/ACTILLION #\d+/)).toBeVisible();
  await page.waitForTimeout(800);
  await shot(page, "01-home");

  // How to play opens with the keyboard.
  await page.getByRole("button", { name: /HOW TO PLAY/ }).focus();
  await page.keyboard.press("Enter");
  await expect(page.getByText("One run a day. No second tries.")).toBeVisible();
  await shot(page, "12-how-to-play");
  await page.keyboard.press("Enter");

  await launch.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByText(/the clock starts in/)).toBeVisible();
  await shot(page, "02-countdown");

  // Round 1: a reject, then a rare right answer.
  await expect(page.getByRole("heading", { name: "Name a fraction equal to 0.75" })).toBeVisible();
  await expect(page.getByLabel("Your answer")).toBeVisible({ timeout: 10_000 });
  await shot(page, "03-prompt");
  await answer(page, "0.75");
  await expect(page.getByText("that’s a decimal. write it as a/b. try again")).toBeVisible();
  await shot(page, "13-not-on-key");
  await answer(page, "27/36");
  await page.waitForTimeout(1200);
  await shot(page, "04-answer-flies");
  await climb(page, 1, "27-36");

  // Round 2: a typo gets a did-you-mean, then confirm it.
  await answer(page, "nonetheles");
  await expect(page.getByText(/“nonetheles” → “nonetheless”/i)).toBeVisible();
  await expect(page.getByRole("button", { name: "CONFIRM" })).toBeVisible();
  await shot(page, "14-did-you-mean");
  await page.keyboard.press("Enter");
  await climb(page, 2, "nonetheless");

  await answer(page, "89");
  await climb(page, 3, "89");
  await answer(page, "Exultant");
  await climb(page, 4, "exultant");
  await answer(page, "(0.5, 2)");
  await climb(page, 5, "point");
  await answer(page, "Radon");
  await climb(page, 6, "radon");

  // Round 7: let the clock run out.
  await expect(page.getByLabel("Your answer")).toBeVisible({ timeout: 10_000 });
  await expect(page.getByRole("timer")).toHaveAttribute("aria-label", /^[1-5] seconds left/, { timeout: 30_000 });
  await shot(page, "15-clock-running-out");
  await expect(page.getByText("NO ANSWER")).toBeVisible({ timeout: 15_000 });
  await climb(page, 7, "no-answer");

  // Results.
  await expect(page.getByText(/RUN #\d+ COMPLETE/)).toBeVisible({ timeout: 10_000 });
  const total = Number(await page.locator("text=/^\\d{2,3}$/").first().textContent());
  expect(total).toBeGreaterThan(0);
  await expect(page.getByText(/FIRST TO FINISH|BETTER THAN \d+%/)).toBeVisible();
  await page.waitForTimeout(800);
  await shot(page, "09-results");

  await page.getByRole("button", { name: "Round 1, show every answer" }).click();
  await expect(page.getByText("27/36  · you")).toBeVisible();
  await page.getByLabel("Search every answer").fill("3/4");
  await shot(page, "10-answer-key");

  // The waitlist form at the end of the run.
  const waitlist = page.getByRole("form", { name: "Join the Aptora waitlist" });
  await expect(page.getByRole("heading", { name: /climb this high on the real ACT or SAT/ })).toBeVisible();
  await waitlist.getByLabel("First name").fill("Jordan");
  await waitlist.getByLabel("Email address").fill(`jordan-${test.info().project.name}-${Date.now()}@example.com`);
  await waitlist.scrollIntoViewIfNeeded();
  await shot(page, "09b-waitlist-form");
  await waitlist.getByRole("button", { name: "Get Early Access" }).click();
  await expect(page.getByText("You're on the list!")).toBeVisible({ timeout: 10_000 });
  await shot(page, "09c-waitlist-joined");

  // Copy result: the clipboard holds the share text and no answers.
  await page.getByRole("button", { name: "COPY RESULT" }).click();
  await expect(page.getByText("COPIED TO CLIPBOARD")).toBeVisible();
  const copied = await page.evaluate(() => navigator.clipboard.readText());
  expect(copied).toMatch(new RegExp(`^Actillion #\\d+ 🚀\\n${total}\\n.+\\naptoraprep\\.com/actillion$`, "u"));
  expect(copied).not.toMatch(/27\/36|Radon|89/);
  await shot(page, "11-copied-result");

  // Leaderboards: real data or labeled empty states.
  await page.getByRole("button", { name: "Back to results" }).click();
  await page.getByRole("button", { name: "LEADERBOARD" }).click();
  await expect(page.getByRole("tab", { name: "MY SCHOOL" })).toHaveAttribute("aria-selected", "true");
  await expect(page.getByText("Add your school to join its board")).toBeVisible();
  await shot(page, "23-empty-school-board");
  await page.getByRole("tab", { name: "FRIENDS" }).click();
  await expect(page.getByText("No friends here yet")).toBeVisible();
  await page.getByRole("tab", { name: "SCHOOL VS SCHOOL" }).click();
  await expect(page.getByText(/No school has 5 finished runs yet|AVERAGE SCORE TODAY/)).toBeVisible();

  // Invite.
  await page.getByRole("tab", { name: "FRIENDS" }).click();
  await page.getByRole("button", { name: "INVITE FRIENDS" }).click();
  await expect(page.getByText(/aptoraprep\.com\/actillion\/f\/\w+/)).toBeVisible();
  await expect(page.getByText(new RegExp(`hit ${total} on Actillion #\\d+`))).toBeVisible();
  await shot(page, "24-invite");

  // Save the streak with a school, then the school board shows this run.
  await page.goto("/actillion");
  await expect(page.getByText(/RUN #\d+ COMPLETE/)).toBeVisible();
  await shot(page, "17-already-played");
  await page.getByRole("button", { name: "SEE RESULTS" }).click();
  await page.getByRole("button", { name: "SAVE", exact: true }).click();
  await shot(page, "19-save-your-streak");
  await page.getByLabel("First name").fill("Sam");
  await page.getByLabel("Email").fill(`sam-${test.info().project.name}-${Date.now()}@example.com`);
  await page.getByLabel("School").fill("Riverside High");
  await page.getByRole("button", { name: "SAVE MY STREAK" }).click();
  await expect(page.getByText(/RIVERSIDE HIGH · TODAY|You’re Riverside High’s first player today/)).toBeVisible();
  await shot(page, "20-leaderboard-my-school");

  expect(errors).toEqual([]);
});
