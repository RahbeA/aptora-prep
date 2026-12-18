/**
 * A1 acceptance: land on /?utm_source=tiktok&series=beat-ace&ep=4, browse two pages, then sign up.
 * All of it is stored, on the waitlist path and on the account path.
 *
 * Reads the stored rows with `manage.py shell`, so run it against your own servers with the same
 * DATABASE_URL in this shell, and PYTHON set to the backend's Python (as e2e/start-backend.sh).
 */
import { execFileSync } from "node:child_process";
import path from "node:path";
import { expect, test, type BrowserContext, type Page } from "@playwright/test";

const BACKEND = path.resolve(process.cwd(), "..", "backend");
const LANDING = "/?utm_source=tiktok&series=beat-ace&ep=4";
const EXPECTED = { utm_source: "tiktok", series: "beat-ace", ep: "4", landing_path: "/" };

/** One stored row, read straight from the database. */
function stored(model: "waitlist" | "account", email: string): Record<string, string> {
  const code =
    model === "waitlist"
      ? `from waitlist.models import WaitlistSignup as M; r = M.objects.get(email=${JSON.stringify(email)})`
      : `from accounts.models import SignupSource as M; r = M.objects.get(user__email=${JSON.stringify(email)})`;
  const out = execFileSync(
    process.env.PYTHON ?? "python",
    ["manage.py", "shell", "-c", `${code}; import json; print(json.dumps({f.name: str(getattr(r, f.name)) for f in M._meta.fields}))`],
    { cwd: BACKEND, encoding: "utf8" },
  );
  return JSON.parse(out.trim().split("\n").pop()!);
}

/**
 * A direct visit first (which must not lock out a later campaign), then the TikTok landing, then two more
 * pages. The last has its own UTMs, which must not win: campaign to campaign stays first touch.
 */
async function landAndBrowse(page: Page, context: BrowserContext) {
  await page.goto("/");
  const direct = (await context.cookies()).find((c) => c.name === "aptora_ft");
  expect(JSON.parse(decodeURIComponent(direct!.value))).toMatchObject({ utm_source: "", series: "", landing_path: "/" });
  await page.goto(LANDING, { referer: "https://www.tiktok.com/@aptora?lang=en" });
  await page.goto("/about");
  await page.goto("/faq?utm_source=youtube&series=a-or-b&ep=9");

  const cookie = (await context.cookies()).find((c) => c.name === "aptora_ft");
  expect(cookie, "first-touch cookie").toBeTruthy();
  expect(cookie!.path).toBe("/");
  expect(cookie!.sameSite).toBe("Lax");
  const days = (cookie!.expires - Date.now() / 1000) / 86400;
  expect(days).toBeGreaterThan(29.9);
  expect(days).toBeLessThanOrEqual(30);
  expect(JSON.parse(decodeURIComponent(cookie!.value))).toMatchObject({ ...EXPECTED, referrer: "https://www.tiktok.com/@aptora" });
}

test("waitlist signup stores the first touch", async ({ page, context }) => {
  await landAndBrowse(page, context);
  const email = `a1-waitlist-${Date.now()}@aptora.test`;
  await page.goto("/waitlist");
  const form = page.locator("form").filter({ has: page.getByRole("button", { name: "Get Early Access" }) });
  await form.getByLabel("First name").fill("Ari");
  await form.getByLabel("Email").fill(email);
  const sent = page.waitForResponse((r) => r.url().endsWith("/api/waitlist/") && r.request().method() === "POST");
  await form.getByRole("button", { name: "Get Early Access" }).click();
  const res = await sent;
  expect(await res.json()).toEqual({ ok: true });

  expect(stored("waitlist", email)).toMatchObject({ ...EXPECTED, referrer: "https://www.tiktok.com/@aptora" });
});

test("account signup stores the first touch", async ({ page, context }) => {
  await landAndBrowse(page, context);
  const email = `a1-account-${Date.now()}@aptora.test`;
  await page.goto("/signup");
  await page.getByRole("button", { name: /I'm a student/ }).click();
  await page.getByRole("button", { name: "Continue with email" }).click();
  await page.getByLabel("First name").fill("Ari");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill("Correct-Horse-42");
  await page.getByRole("button", { name: "11th" }).click();
  await page.getByLabel("Birth month").selectOption({ label: "March" });
  await page.getByLabel("Birth year").selectOption(String(new Date().getFullYear() - 16));
  await page.getByRole("checkbox").check();
  const sent = page.waitForResponse((r) => r.url().endsWith("/api/auth/signup/"));
  await page.getByRole("button", { name: "Create account" }).click();
  expect((await sent).status()).toBe(201);

  expect(stored("account", email)).toMatchObject({ ...EXPECTED, referrer: "https://www.tiktok.com/@aptora" });
  // The account's own data export shows it too.
  const exported = await (await page.request.get("/api/auth/export/")).json();
  expect(exported.signup_source).toMatchObject(EXPECTED);
});
