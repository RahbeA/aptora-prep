/**
 * B2 acceptance, with Stripe mocked as in billing.spec.ts: the student makes a link with a note; the
 * parent opens it, creates an account (or signs in), pays through Checkout, and Pro applies to that
 * student. Checkout is replaced by a redirect back and Stripe's webhook is sent signed by this test.
 *
 * Run Django with STRIPE_SECRET_KEY=sk_test_e2e, STRIPE_WEBHOOK_SECRET=whsec_e2e, STRIPE_PRICE_PRO=price_e2e
 * STRIPE_OFFLINE=1 and SITE_URL=<this Vite origin>; the same DATABASE_URL in this shell; PYTHON set to the backend's Python.
 *
 * The link is /pay#t=<token>. After the run, every text column in the database is searched for the tokens.
 */
import { createHmac } from "node:crypto";
import { execFileSync } from "node:child_process";
import path from "node:path";
import { expect, test, type Browser, type Page } from "@playwright/test";

const BACKEND = path.resolve(process.cwd(), "..", "backend");
const SECRET = process.env.STRIPE_WEBHOOK_SECRET ?? "whsec_e2e";
const DOMAIN = "b2.aptora.test";
const PASSWORD = "Correct-Horse-42";
const YEAR = new Date().getFullYear();

function shell(code: string): string {
  const out = execFileSync(process.env.PYTHON ?? "python", ["manage.py", "shell", "-c", code], { cwd: BACKEND, encoding: "utf8" });
  return out.trim().split("\n").pop()!;
}

function makeUser(email: string, role: "parent" | "student", first: string) {
  return shell(
    `from django.contrib.auth.models import User; from accounts.models import Profile; from accounts.consent import accept_terms; ` +
    `from learning.models import StudyProfile; from django.utils import timezone\n` +
    `u = User.objects.create_user(username="${email}", email="${email}", password="${PASSWORD}", first_name="${first}")\n` +
    `p = Profile.objects.create(user=u, role="${role}", email_verified=True); p.save(update_fields=accept_terms(p, 1, timezone.localdate().year - 40))\n` +
    (role === "student" ? `StudyProfile.objects.create(user=u, onboarded=True)\n` : "") +
    `print(u.pk)`,
  );
}

let seq = 0;
const tokens: string[] = [];
async function webhook(page: Page, type: string, object: Record<string, unknown>) {
  const body = JSON.stringify({ id: `evt_b2_${Date.now()}_${++seq}`, type, created: Math.floor(Date.now() / 1000) + seq, livemode: false, data: { object } });
  const t = Math.floor(Date.now() / 1000);
  const sig = createHmac("sha256", SECRET).update(`${t}.${body}`).digest("hex");
  const res = await page.request.post("/api/billing/webhook/", { data: body, headers: { "Content-Type": "application/json", "Stripe-Signature": `t=${t},v1=${sig}` } });
  expect(res.status()).toBe(200);
}

/** What Stripe sends after the parent pays: the ids come from the metadata our server put on the session. */
async function stripePays(page: Page, studentId: string, parentEmail: string) {
  const ids = JSON.parse(shell(
    `import json; from billing.models import PayRequest; from django.contrib.auth.models import User\n` +
    `r = PayRequest.objects.filter(student_id=${studentId}).first(); p = User.objects.get(email="${parentEmail}")\n` +
    `print(json.dumps({"user_id": str(${studentId}), "payer_id": str(p.pk), "pay_request": str(r.pk)}))`,
  ));
  // Real Checkout makes the parent's own Stripe customer first (billing.views.ensure_customer); stand in for that.
  const customer = `cus_parent_${ids.payer_id}`;
  shell(`from billing.models import Subscription; Subscription.objects.update_or_create(user_id=${ids.payer_id}, defaults={"stripe_customer_id": "${customer}"}); print("ok")`);
  await webhook(page, "checkout.session.completed", { client_reference_id: studentId, customer, subscription: `sub_${studentId}`, metadata: ids });
  await webhook(page, "customer.subscription.created", {
    id: `sub_${studentId}`, object: "subscription", customer, status: "active", cancel_at_period_end: false,
    current_period_end: Math.floor(Date.now() / 1000) + 30 * 86400, metadata: ids,
  });
}

async function signIn(browser: Browser, email: string) {
  const page = await (await browser.newContext()).newPage();
  await page.goto("/login");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: /log in/i }).click();
  await page.waitForURL(/\/(app|parent)\//);
  return page;
}

async function studentLink(browser: Browser, email: string, note: string) {
  const student = await signIn(browser, email);
  await student.goto("/app/settings#subscription");
  const ask = student.getByTestId("ask-parent");
  await ask.getByRole("button", { name: "Ask a parent to pay" }).click();
  await ask.getByLabel("Note for your parent (optional)").fill(note);
  await ask.getByRole("button", { name: "Make a link" }).click();
  const url = await ask.getByLabel("Pay link").inputValue();
  expect(url).toMatch(/\/pay#t=[A-Za-z0-9_-]{20,}$/);
  const u = new URL(url);
  tokens.push(u.hash.slice(3));
  return { student, path: u.pathname + u.hash };
}

async function payAsParent(parent: Page, studentName: string, note: string) {
  await expect(parent.getByRole("heading", { name: `${studentName} asked you to pay for Aptora Pro` })).toBeVisible();
  await expect(parent.getByText(note)).toBeVisible();
  expect(parent.url()).not.toContain("#t="); // the token left the address bar
  await parent.route("**/api/billing/pay/checkout/", (route) => route.fulfill({ json: { url: "/pay?checkout=success" } }));
  await parent.getByRole("button", { name: "Pay with Stripe" }).click();
  await expect(parent.getByRole("heading", { name: "Thanks!" })).toBeVisible();
}

test.beforeAll(() => {
  shell(`from django.contrib.auth.models import User; User.objects.filter(email__endswith="@${DOMAIN}").delete(); print("ok")`);
});

test("a parent with an account opens the link, pays, and the student gets Pro", async ({ browser }) => {
  const studentId = makeUser(`jordan@${DOMAIN}`, "student", "Jordan");
  makeUser(`dana@${DOMAIN}`, "parent", "Dana");
  const note = "Can you get me Pro for the March SAT?";
  const { student, path: linkPath } = await studentLink(browser, `jordan@${DOMAIN}`, note);

  // Opened signed out: log in, come straight back.
  const parent = await (await browser.newContext()).newPage();
  await parent.goto(linkPath);
  await expect(parent.getByRole("heading", { name: "Your student asked you to pay for Aptora Pro" })).toBeVisible();
  await expect(parent.getByText(note)).toHaveCount(0); // nothing about the student before sign-in
  await parent.getByRole("link", { name: "Log in" }).click();
  await parent.getByLabel("Email").fill(`dana@${DOMAIN}`);
  await parent.getByLabel("Password").fill(PASSWORD);
  await parent.getByRole("button", { name: /log in/i }).click();
  await parent.waitForURL((u) => u.pathname === "/pay");

  await payAsParent(parent, "Jordan", note);
  expect((await (await student.request.get("/api/billing/")).json()).pro).toBe(false); // nothing before the webhook
  await stripePays(parent, studentId, `dana@${DOMAIN}`);
  await expect(parent.getByRole("heading", { name: "Jordan has Pro" })).toBeVisible({ timeout: 15_000 });

  // Pro applies to the student, paid by Dana, managed by Dana.
  await student.reload();
  await expect(student.locator("#subscription")).toContainText("Paid by Dana.");
  expect((await (await student.request.get("/api/auth/me/")).json()).user.pro).toBe(true);
  expect((await (await parent.request.get("/api/auth/me/")).json()).user.pro).toBe(false);
  await parent.goto("/parent/settings#subscription");
  await expect(parent.getByTestId("paying-for")).toContainText("Jordan: Pro, $25/month.");
  await expect(parent.getByRole("button", { name: "Manage subscription" })).toBeVisible();

  // The link is used up.
  await parent.goto(linkPath);
  await expect(parent.getByRole("heading", { name: "Jordan has Pro" })).toBeVisible();
});

test("a new parent creates an account from the link and comes back to pay", async ({ browser }) => {
  const studentId = makeUser(`riley@${DOMAIN}`, "student", "Riley");
  const note = "Please!";
  const { path: linkPath } = await studentLink(browser, `riley@${DOMAIN}`, note);
  const email = `newparent@${DOMAIN}`;

  const parent = await (await browser.newContext()).newPage();
  await parent.goto(linkPath);
  await parent.getByRole("link", { name: "Create a parent account" }).click();
  await parent.getByRole("button", { name: /I'm a parent or guardian/ }).click();
  await parent.getByRole("button", { name: "Continue with email" }).click();
  await parent.getByLabel("First name").fill("Morgan");
  await parent.getByLabel("Email").fill(email);
  await parent.getByLabel("Password").fill(PASSWORD);
  await parent.getByLabel("Birth month").selectOption({ label: "March" });
  await parent.getByLabel("Birth year").selectOption(String(YEAR - 45));
  await parent.getByRole("checkbox").check();
  await parent.getByRole("button", { name: "Create account" }).click();
  await parent.waitForURL(/\/verify/);
  const code = shell(`from django.contrib.auth.models import User; from accounts.models import EmailCode; print(EmailCode.issue(User.objects.get(email="${email}")))`);
  for (const [i, d] of [...code].entries()) await parent.getByLabel(`Digit ${i + 1}`).fill(d);
  await parent.getByRole("button", { name: "Verify and continue" }).click();
  await parent.waitForURL((u) => u.pathname === "/pay");

  await payAsParent(parent, "Riley", note);
  await stripePays(parent, studentId, email);
  await expect(parent.getByRole("heading", { name: "Riley has Pro" })).toBeVisible({ timeout: 15_000 });
});

test("a student can't pay from the link, and a turned-off link stops working", async ({ browser }) => {
  makeUser(`casey@${DOMAIN}`, "student", "Casey");
  makeUser(`sib@${DOMAIN}`, "student", "Sib");
  makeUser(`pat@${DOMAIN}`, "parent", "Pat");
  const { student, path: linkPath } = await studentLink(browser, `casey@${DOMAIN}`, "hi");
  const other = await signIn(browser, `sib@${DOMAIN}`);
  await other.goto(linkPath);
  await expect(other.getByRole("heading", { name: "Open this with a parent account" })).toBeVisible();

  await student.reload();
  await student.getByTestId("ask-parent").getByRole("button", { name: "Turn it off" }).click();
  const parent = await signIn(browser, `pat@${DOMAIN}`);
  await parent.goto(linkPath);
  await expect(parent.getByRole("heading", { name: "This link doesn't work anymore" })).toBeVisible();
});

test("a signed-in student who didn't make the link sees no name or note", async ({ browser }) => {
  makeUser(`ana@${DOMAIN}`, "student", "Ana");
  makeUser(`nosy@${DOMAIN}`, "student", "Nosy");
  const { path: linkPath } = await studentLink(browser, `ana@${DOMAIN}`, "secret note");
  const other = await signIn(browser, `nosy@${DOMAIN}`);
  await other.goto(linkPath);
  await expect(other.getByRole("heading", { name: "Open this with a parent account" })).toBeVisible();
  await expect(other.getByText("secret note")).toHaveCount(0);
  await expect(other.getByText("Ana")).toHaveCount(0);
});

test.afterAll(() => {
  // No table stores a pay token anywhere: not attribution, analytics, audit, sessions or the request itself.
  expect(tokens.length).toBeGreaterThan(0);
  const found = shell(
    `from django.apps import apps; from django.db.models import CharField, TextField, JSONField; from django.db.models.functions import Cast\n` +
    `toks = ${JSON.stringify(tokens)}; hits = []\n` +
    `for m in apps.get_models():\n` +
    `    for f in m._meta.concrete_fields:\n` +
    `        if not isinstance(f, (CharField, TextField, JSONField)): continue\n` +
    `        qs = m.objects.annotate(_t=Cast(f.name, TextField()))\n` +
    `        hits += [f"{m.__name__}.{f.name}" for t in toks if qs.filter(_t__contains=t).exists()]\n` +
    `print(len(hits), hits)`,
  );
  expect(found).toBe("0 []");
});
