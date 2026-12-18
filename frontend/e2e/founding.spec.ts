/**
 * A5 acceptance: signing up with waitlist row #37's email grants Pro with no payment; row #101's doesn't.
 *
 * Seeds 101 waitlist rows (all @a5.aptora.test) with `manage.py shell`, so run it against your own
 * servers with the same DATABASE_URL in this shell and PYTHON set to the backend's Python. It needs a
 * waitlist with at most 63 other Founding 100 rows: it removes its own rows first and skips otherwise.
 */
import { execFileSync } from "node:child_process";
import path from "node:path";
import { expect, test, type Page } from "@playwright/test";

const BACKEND = path.resolve(process.cwd(), "..", "backend");
const DOMAIN = "a5.aptora.test";
const YEAR = new Date().getFullYear();

function shell(code: string): string {
  const out = execFileSync(process.env.PYTHON ?? "python", ["manage.py", "shell", "-c", code], { cwd: BACKEND, encoding: "utf8" });
  return out.trim().split("\n").pop()!;
}

test.beforeAll(() => {
  const others = shell(
    `from django.contrib.auth.models import User; from waitlist.models import WaitlistSignup as W; ` +
    `User.objects.filter(email__endswith="@${DOMAIN}").delete(); W.objects.filter(email__endswith="@${DOMAIN}").delete(); ` +
    `print(W.objects.filter(founding_100=True).count())`,
  );
  // Earlier Founding rows take spots first; row #37 still gets one while at most 63 are taken.
  test.skip(Number(others) > 63, "Too many Founding 100 spots already taken in this database; use a fresh waitlist.");
  shell(
    `import datetime as dt; from waitlist.models import WaitlistSignup as W; from waitlist.founding import assign; ` +
    `base = dt.datetime(2020, 1, 1, tzinfo=dt.timezone.utc)\n` +
    `for i in range(101):\n` +
    `    s = W.objects.create(first_name="R", email=f"row{i + 1}@${DOMAIN}"); W.objects.filter(pk=s.pk).update(created_at=base + dt.timedelta(minutes=i))\n` +
    `assign(); print("ok")`,
  );
});

async function signUpAndVerify(page: Page, email: string) {
  await page.goto("/signup");
  await page.getByRole("button", { name: /I'm a student/ }).click();
  await page.getByRole("button", { name: "Continue with email" }).click();
  await page.getByLabel("First name").fill("Sam");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill("Correct-Horse-42");
  await page.getByRole("button", { name: "11th" }).click();
  await page.getByLabel("Birth month").selectOption({ label: "March" });
  await page.getByLabel("Birth year").selectOption(String(YEAR - 16));
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Create account" }).click();
  await page.waitForURL(/\/verify/);
  // The real code went to the console mail backend; issue a fresh one we can read (only its hash is stored).
  const code = shell(
    `from django.contrib.auth.models import User; from accounts.models import EmailCode; ` +
    `print(EmailCode.issue(User.objects.get(email=${JSON.stringify(email.toLowerCase())})))`,
  );
  for (const [i, d] of [...code].entries()) await page.getByLabel(`Digit ${i + 1}`).fill(d);
  await page.getByRole("button", { name: "Verify and continue" }).click();
  await page.waitForURL(/\/app\//);
  // Skip onboarding so the settings page opens directly.
  shell(
    `from django.contrib.auth.models import User; from learning.models import StudyProfile; ` +
    `StudyProfile.objects.update_or_create(user=User.objects.get(email=${JSON.stringify(email.toLowerCase())}), defaults={"onboarded": True})`,
  );
  return (await (await page.request.get("/api/auth/me/")).json()).user;
}

test("row #37's email gets Pro with no payment", async ({ page }) => {
  const user = await signUpAndVerify(page, `ROW37@${DOMAIN}`);
  expect(user).toMatchObject({ pro: true, founding_100: true });
  await page.goto("/app/settings#subscription");
  await expect(page.getByText("Pro, free for good.")).toBeVisible();
});

test("row #101's email doesn't", async ({ page }) => {
  const user = await signUpAndVerify(page, `row101@${DOMAIN}`);
  expect(user).toMatchObject({ pro: false, founding_100: false });
  await page.goto("/app/settings#subscription");
  await expect(page.getByText("Free plan.")).toBeVisible();
});
