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
  // The prompt card must stay put during the countdown, not be rebuilt (it used to re-run its
  // rise animation five times a second, which looked like a glitch).
  const heading = page.getByRole("heading", { name: "Name a fraction equal to 0.75" });
  await expect(heading).toBeVisible();
  await heading.evaluate((el) => ((window as unknown as { __card: Element }).__card = el));
  await page.waitForTimeout(1_000);
  expect(await heading.evaluate((el) => el === (window as unknown as { __card: Element }).__card)).toBe(true);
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
  // The score gets the screen to itself first; the waitlist pops up about 3 seconds later.
  const dialog = page.getByRole("dialog", { name: /test day/ });
  await expect(dialog).toHaveCount(0);
  await shot(page, "09-results");
  await expect(dialog).toBeVisible({ timeout: 6_000 });
  await expect(dialog).toContainText(`${total} / 700`);
  await page.waitForTimeout(700);
  await shot(page, "09b-waitlist-modal");
  await page.getByRole("button", { name: "Close and keep reading my results" }).click();
  await expect(dialog).toHaveCount(0);

  // Closed once: it doesn't pop up again today on this device.
  await page.reload();
  await page.getByRole("button", { name: "SEE RESULTS" }).click();
  await expect(page.getByText(/RUN #\d+ COMPLETE/)).toBeVisible();
  await page.waitForTimeout(4_000);
  await expect(page.getByRole("dialog")).toHaveCount(0);

  // With no friends yet, the results page invites them to race.
  await expect(page.getByRole("button", { name: /^RACE YOUR FRIENDS/ })).toBeVisible();

  await page.getByRole("button", { name: "Round 1, show every answer" }).click();
  await expect(page.getByText("27/36  · you")).toBeVisible();
  await page.getByLabel("Search every answer").fill("3/4");
  await shot(page, "10-answer-key");

  // The button at the end of the results opens it again; joining works from the dialog.
  await page.getByRole("button", { name: "GET EARLY ACCESS" }).click();
  await expect(dialog).toBeVisible();
  const waitlist = dialog.getByRole("form", { name: "Join the Aptora waitlist" });
  await waitlist.getByLabel("First name").fill("Jordan");
  await waitlist.getByLabel("Email address").fill(`jordan-${test.info().project.name}-${Date.now()}@example.com`);
  await waitlist.getByRole("button", { name: "Get Early Access" }).click();
  await expect(page.getByText("You're on the list!")).toBeVisible({ timeout: 10_000 });
  await shot(page, "09c-waitlist-joined");
  await page.getByRole("button", { name: "BACK TO MY RESULTS" }).click();
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await expect(page.getByText("You're on the Aptora waitlist.", { exact: false })).toBeVisible();

  // Copy result: the clipboard holds the share text and no answers.
  await page.getByRole("button", { name: "COPY RESULT" }).click();
  await expect(page.getByText("COPIED TO CLIPBOARD")).toBeVisible();
  await expect(page.getByRole("img", { name: /^Share image: Actillion #\d+/ })).toBeVisible({ timeout: 10_000 });
  const copied = await page.evaluate(() => navigator.clipboard.readText());
  expect(copied).toMatch(new RegExp(`^Actillion #\\d+ 🚀\\n${total}\\n.+\\naptoraprep\\.com/actillion$`, "u"));
  expect(copied).not.toMatch(/27\/36|Radon|89/);
  await shot(page, "11-copied-result");

  // Leaderboard: just friends, with a labeled empty state.
  await page.getByRole("button", { name: "Back to results" }).click();
  await page.getByRole("button", { name: "LEADERBOARD" }).click();
  await expect(page.getByText("No friends here yet")).toBeVisible();
  await shot(page, "21-leaderboard-friends-empty");

  // Invite: an optional first name, then the spoiler-free teaser uses it.
  await page.getByRole("button", { name: "INVITE FRIENDS" }).click();
  await expect(page.getByText(/aptoraprep\.com\/actillion\/f\/\w+/)).toBeVisible();
  await page.getByLabel(/YOUR FIRST NAME/).fill("Sam");
  await page.keyboard.press("Enter");
  await expect(page.getByText(new RegExp(`Sam hit ${total} on Actillion #\\d+`))).toBeVisible();
  await shot(page, "24-invite");

  // Coming back today shows the finished run, not a new one.
  await page.goto("/actillion");
  await expect(page.getByText(/RUN #\d+ COMPLETE/)).toBeVisible();
  await expect(page.getByRole("button", { name: /LAUNCH/ })).toHaveCount(0);
  await shot(page, "17-already-played");

  // This device joined, so the waitlist never pops up again.
  await page.getByRole("button", { name: "SEE RESULTS" }).click();
  await page.waitForTimeout(4_000);
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await expect(page.getByRole("button", { name: "GET EARLY ACCESS" })).toHaveCount(0);

  expect(errors).toEqual([]);
});

test("friends: invite link banner, add by code, shared board", async ({ browser }) => {
  // Ava names herself on the Friends board and gets her code.
  const ava = await (await browser.newContext()).newPage();
  await ava.goto("/actillion");
  await ava.getByRole("link", { name: "LEADERBOARD", exact: true }).click();
  await ava.getByLabel(/ADD YOUR FIRST NAME/).fill("Ava");
  await ava.getByRole("button", { name: "SAVE" }).click();
  const code = (await ava.getByText(/^YOUR CODE:/).locator("span").innerText()).trim();
  expect(code).toMatch(/^[A-Za-z0-9]+$/);

  // Her invite link lands on the game with a banner that names her.
  const ben = await (await browser.newContext()).newPage();
  await ben.goto(`/actillion/f/${code}/`);
  await expect(ben.getByText("AVA INVITED YOU")).toBeVisible();
  await expect(ben.getByText(/Ava hasn.t climbed yet today/)).toBeVisible();
  await expect(ben).toHaveURL(/\/actillion\/?$/);
  await shot(ben, "30-invited-banner");

  // Cal adds her by code; both boards now show each other.
  const cal = await (await browser.newContext()).newPage();
  await cal.goto("/actillion");
  await cal.getByRole("link", { name: "LEADERBOARD", exact: true }).click();
  await cal.getByLabel(/GOT A FRIEND/).fill(code.toLowerCase());
  await cal.getByRole("button", { name: "ADD", exact: true }).click();
  await expect(cal.getByText("Ava is on your board now.")).toBeVisible();
  await expect(cal.getByText("Ava", { exact: true })).toBeVisible();
  await shot(cal, "31-board-with-friend");
  await cal.getByLabel(/GOT A FRIEND/).fill("ZZZZZZZZ");
  await cal.getByRole("button", { name: "ADD", exact: true }).click();
  await expect(cal.getByRole("alert")).toContainText("No climber has that code");

  await ava.reload();
  await ava.getByRole("link", { name: "LEADERBOARD", exact: true }).click();
  await expect(ava.getByText("Climber", { exact: true })).toBeVisible();
  await ava.getByRole("tab", { name: "THIS WEEK" }).click();
  await shot(ava, "32-board-week");
});
