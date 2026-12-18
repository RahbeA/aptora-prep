/**
 * Linking acceptance: a student enters a parent's code (or opens the parent's invite link) and the link
 * becomes active after the student accepts. Also: a parent can delete their account from settings.
 *
 * Creates its own users (all @link.aptora.test) with `manage.py shell`, so run it against your own
 * servers with the same DATABASE_URL in this shell and PYTHON set to the backend's Python.
 */
import { execFileSync } from "node:child_process";
import path from "node:path";
import { expect, test, type Browser, type Page } from "@playwright/test";

const BACKEND = path.resolve(process.cwd(), "..", "backend");
const DOMAIN = "link.aptora.test";
const PASSWORD = "Correct-Horse-42";

function shell(code: string): string {
  const out = execFileSync(process.env.PYTHON ?? "python", ["manage.py", "shell", "-c", code], { cwd: BACKEND, encoding: "utf8" });
  return out.trim().split("\n").pop()!;
}

function makeUser(email: string, role: "parent" | "student", first: string) {
  shell(
    `from django.contrib.auth.models import User; from accounts.models import Profile; from accounts.consent import accept_terms; ` +
    `from learning.models import StudyProfile; from django.utils import timezone\n` +
    `u = User.objects.create_user(username="${email}", email="${email}", password="${PASSWORD}", first_name="${first}")\n` +
    `p = Profile.objects.create(user=u, role="${role}", email_verified=True); p.save(update_fields=accept_terms(p, 1, timezone.localdate().year - 40))\n` +
    (role === "student" ? `StudyProfile.objects.create(user=u, onboarded=True)\n` : "") +
    `print("ok")`,
  );
}

test.beforeAll(() => {
  shell(`from django.contrib.auth.models import User; User.objects.filter(email__endswith="@${DOMAIN}").delete(); print("ok")`);
  makeUser(`dana@${DOMAIN}`, "parent", "Dana");
  makeUser(`jordan@${DOMAIN}`, "student", "Jordan");
  makeUser(`riley@${DOMAIN}`, "student", "Riley");
});

async function signIn(browser: Browser, email: string): Promise<Page> {
  const page = await (await browser.newContext()).newPage();
  await page.goto("/login");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: /log in/i }).click();
  await page.waitForURL(/\/(app|parent)\//);
  return page;
}

async function parentCode(parent: Page) {
  await parent.goto("/parent/settings#code");
  const shown = (await parent.getByTestId("parent-code").textContent())!;
  expect(shown).toMatch(/^[A-Z0-9]{3}-[A-Z0-9]{3}$/);
  return shown;
}

test("a student connects with the parent's code after accepting", async ({ browser }) => {
  const parent = await signIn(browser, `dana@${DOMAIN}`);
  const code = await parentCode(parent);

  const student = await signIn(browser, `jordan@${DOMAIN}`);
  await student.goto("/app/settings#parent");
  await student.getByLabel("Parent code").fill("ZZZ-ZZZ");
  await student.getByRole("button", { name: "Connect", exact: true }).click();
  await expect(student.getByRole("alert")).toContainText("doesn't match");

  await student.getByLabel("Parent code").fill(code.toLowerCase());
  await student.getByRole("button", { name: "Connect", exact: true }).click();
  const preview = student.getByTestId("join-preview");
  await expect(preview).toContainText("Connect with Dana?");
  // Not connected yet: the parent sees nothing until the student accepts.
  await parent.reload();
  await expect(parent.getByText("No students yet.")).toBeVisible();

  await preview.getByRole("button", { name: "Accept" }).click();
  await expect(student.getByText("Connected to Dana")).toBeVisible();
  await expect(student.getByRole("button", { name: "Disconnect" })).toBeVisible();

  await parent.reload();
  await expect(parent.locator("#students").getByText("Connected", { exact: true })).toBeVisible();
  await expect(parent.locator("#students")).toContainText("Jordan");
});

test("a student connects with the parent's invite link, after signing in", async ({ browser }) => {
  const parent = await signIn(browser, `dana@${DOMAIN}`);
  await parent.goto("/parent/settings#code");
  await expect(parent.getByTestId("parent-code")).toBeVisible();
  const { token } = await (await parent.request.get("/api/family/code/")).json();

  const page = await (await browser.newContext()).newPage();
  await page.goto(`/app/settings?parent=${encodeURIComponent(token)}#parent`);
  await page.waitForURL(/\/login/);
  await page.getByLabel("Email").fill(`riley@${DOMAIN}`);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: /log in/i }).click();
  await page.waitForURL(/\/app\/settings/);
  await expect(page).not.toHaveURL(/parent=/);
  const preview = page.getByTestId("join-preview");
  await expect(preview).toContainText("Connect with Dana?");
  await preview.getByRole("button", { name: "Accept" }).click();
  await expect(page.getByText("Connected to Dana")).toBeVisible();
});

test("making a new code turns off the old one", async ({ browser }) => {
  const parent = await signIn(browser, `dana@${DOMAIN}`);
  const old = await parentCode(parent);
  await parent.getByRole("button", { name: "Make a new code" }).click();
  await parent.getByRole("dialog").getByRole("button", { name: "Make a new code" }).click();
  await expect(parent.getByTestId("parent-code")).not.toHaveText(old);

  const student = await signIn(browser, `jordan@${DOMAIN}`);
  await student.goto("/app/settings#parent");
  await student.getByLabel("Parent code").fill(old);
  await student.getByRole("button", { name: "Connect", exact: true }).click();
  await expect(student.getByRole("alert")).toContainText("doesn't match");
});

test("a parent deletes their account from settings", async ({ browser }) => {
  makeUser(`gone@${DOMAIN}`, "parent", "Gone");
  const parent = await signIn(browser, `gone@${DOMAIN}`);
  await parent.goto("/parent/settings#privacy");
  await parent.getByRole("button", { name: "Delete account" }).click();
  const dialog = parent.getByRole("dialog");
  await expect(dialog).toContainText("Your students keep their own accounts");
  await dialog.getByLabel("Enter your password to confirm").fill("wrong-password-1");
  await dialog.getByRole("button", { name: "Delete account" }).click();
  await expect(dialog.getByRole("alert")).toContainText("isn't your password");
  await dialog.getByLabel("Enter your password to confirm").fill(PASSWORD);
  await dialog.getByRole("button", { name: "Delete account" }).click();
  await parent.waitForURL((u) => u.pathname === "/");
  expect(shell(`from django.contrib.auth.models import User; print(User.objects.filter(email="gone@${DOMAIN}").exists())`)).toBe("False");
});
