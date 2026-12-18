/**
 * A2 acceptance: a 12-year-old can't create an account; a 16-year-old can, with terms acceptance stored.
 * Accounts made before the age gate are asked once after login and can skip it.
 * (Google signup is covered by backend/accounts/test_consent.py: the Google popup can't run here.)
 *
 * Reads and seeds rows with `manage.py shell`, so run it against your own servers with the same
 * DATABASE_URL in this shell, and PYTHON set to the backend's Python (as e2e/start-backend.sh).
 */
import { execFileSync } from "node:child_process";
import path from "node:path";
import { expect, test, type Page } from "@playwright/test";

const BACKEND = path.resolve(process.cwd(), "..", "backend");
const YEAR = new Date().getFullYear();
const PASSWORD = "Correct-Horse-42";

function shell(code: string): string {
  const out = execFileSync(process.env.PYTHON ?? "python", ["manage.py", "shell", "-c", code], { cwd: BACKEND, encoding: "utf8" });
  return out.trim().split("\n").pop()!;
}

function profile(email: string) {
  return JSON.parse(shell(
    `import json; from accounts.models import Profile as P; p = P.objects.filter(user__email=${JSON.stringify(email)}).first(); ` +
    `print(json.dumps(p and {"birth_month": p.birth_month, "birth_year": p.birth_year, "terms_version": p.terms_version, "terms_at": bool(p.terms_accepted_at)}))`,
  ));
}

async function fillSignup(page: Page, email: string, month: string, year: number) {
  await page.goto("/signup");
  await page.getByRole("button", { name: /I'm a student/ }).click();
  await page.getByRole("button", { name: "Continue with email" }).click();
  await page.getByLabel("First name").fill("Sky");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: "10th" }).click();
  await page.getByLabel("Birth month").selectOption({ label: month });
  await page.getByLabel("Birth year").selectOption(String(year));
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Create account" }).click();
}

test("a 12-year-old can't create an account", async ({ page }) => {
  const email = `a2-twelve-${Date.now()}@aptora.test`;
  await fillSignup(page, email, "December", YEAR - 12);
  await expect(page.getByRole("heading", { name: "Sorry, we can't create your account" })).toBeVisible();
  await expect(page.getByText("We haven't saved anything you entered.")).toBeVisible();
  expect(profile(email)).toBeNull();
  expect(shell(`from django.contrib.auth.models import User; print(User.objects.filter(email=${JSON.stringify(email)}).exists())`)).toBe("False");
  // Coming back to the form in the same tab shows the message again.
  await page.goto("/signup");
  await expect(page.getByRole("heading", { name: "Sorry, we can't create your account" })).toBeVisible();
});

test("a 16-year-old can, with terms acceptance stored", async ({ page }) => {
  const email = `a2-sixteen-${Date.now()}@aptora.test`;
  const sent = page.waitForResponse((r) => r.url().endsWith("/api/auth/signup/"));
  await fillSignup(page, email, "March", YEAR - 16);
  expect((await sent).status()).toBe(201);
  expect(profile(email)).toEqual({ birth_month: 3, birth_year: YEAR - 16, terms_version: "2026-12-draft", terms_at: true });
});

for (const choice of ["skip", "save"] as const) {
  test(`an existing account is asked once after login and can ${choice}`, async ({ page }) => {
    const email = `a2-old-${choice}-${Date.now()}@aptora.test`;
    shell(
      `from django.contrib.auth.models import User; from accounts.models import Profile; ` +
      `u = User.objects.create_user(${JSON.stringify(email)}, ${JSON.stringify(email)}, ${JSON.stringify(PASSWORD)}, first_name="Old"); ` +
      `Profile.objects.create(user=u, role="student", grade="11th", email_verified=True)`,
    );
    await page.goto("/login");
    await page.getByLabel("Email").fill(email);
    await page.getByLabel("Password").fill(PASSWORD);
    await page.getByRole("button", { name: /log in/i }).click();
    await expect(page.getByRole("heading", { name: "One quick thing" })).toBeVisible();
    if (choice === "skip") {
      await page.getByRole("button", { name: "Not now" }).click();
      await page.waitForURL(/\/app/);
      expect(profile(email)).toMatchObject({ birth_year: null, terms_at: false });
    } else {
      await page.getByLabel("Birth month").selectOption({ label: "July" });
      await page.getByLabel("Birth year").selectOption(String(YEAR - 17));
      await page.getByRole("checkbox").check();
      await page.getByRole("button", { name: "Save and continue" }).click();
      await page.waitForURL(/\/app/);
      expect(profile(email)).toEqual({ birth_month: 7, birth_year: YEAR - 17, terms_version: "2026-12-draft", terms_at: true });
    }
  });
}

function oldAccount(email: string, extra = "") {
  shell(
    `from django.contrib.auth.models import User; from accounts.models import Profile; from learning.models import StudyProfile\n` +
    `u = User.objects.create_user(${JSON.stringify(email)}, ${JSON.stringify(email)}, ${JSON.stringify(PASSWORD)}, first_name="Old")\n` +
    `p = Profile.objects.create(user=u, role="student", grade="11th", email_verified=True)\n` +
    `StudyProfile.objects.create(user=u, onboarded=True)\n${extra}print("ok")`,
  );
}

test("the app asks again in a new session, and closes the account on an under-13 answer", async ({ browser }) => {
  const email = `a2-young-${Date.now()}@aptora.test`;
  oldAccount(email);
  const page = await (await browser.newContext()).newPage();
  await page.goto("/login");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: /log in/i }).click();
  await page.getByRole("button", { name: "Not now" }).click();
  await page.waitForURL(/\/app/);
  // "Not now" lasts for this browser session: no dialog in the app.
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await page.evaluate(() => sessionStorage.clear());
  await page.reload();
  const dialog = page.getByRole("dialog", { name: "One quick thing" });
  await expect(dialog).toBeVisible();
  await dialog.getByLabel("Birth month").selectOption({ label: "May" });
  await dialog.getByLabel("Birth year").selectOption(String(YEAR - 11));
  await dialog.getByRole("checkbox").check();
  await dialog.getByRole("button", { name: "Save" }).click();
  const closed = page.getByRole("dialog", { name: "This account is closed" });
  await expect(closed).toContainText("we've closed this account");
  expect(profile(email)).toMatchObject({ birth_year: null, terms_at: false });
  expect(shell(`from django.contrib.auth.models import User; print(User.objects.get(email=${JSON.stringify(email)}).is_active)`)).toBe("False");
  await closed.getByRole("button", { name: "OK" }).click();
  await page.waitForURL(/\/login/);
});

test("a new terms version asks only for the terms", async ({ page }) => {
  const email = `a2-terms-${Date.now()}@aptora.test`;
  oldAccount(email, `from accounts.consent import accept_terms\nf = accept_terms(p, 4, ${YEAR - 20}); p.terms_version = "2026-01-old"; p.save()\n`);
  await page.goto("/login");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: /log in/i }).click();
  await expect(page.getByText("Our Terms and Privacy Policy have changed.")).toBeVisible();
  await expect(page.getByLabel("Birth month")).toHaveCount(0);
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Save and continue" }).click();
  await page.waitForURL(/\/app/);
  expect(profile(email)).toEqual({ birth_month: 4, birth_year: YEAR - 20, terms_version: "2026-12-draft", terms_at: true });
});
