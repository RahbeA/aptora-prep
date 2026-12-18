/**
 * B1 acceptance, with Stripe mocked: Checkout itself is replaced by a redirect back to Settings, and
 * Stripe's webhooks are sent by this test, signed with the same secret the server uses. Everything
 * after Checkout (signature check, event dedupe, Subscription row, has_pro, the UI) is the real code.
 * With real test keys, `stripe listen --forward-to` and test card 4242 4242 4242 4242 replace the mocks.
 *
 * Run Django with STRIPE_SECRET_KEY=sk_test_e2e, STRIPE_WEBHOOK_SECRET=whsec_e2e and
 * STRIPE_PRICE_PRO=price_e2e and STRIPE_OFFLINE=1 (the client then refuses every request, so nothing reaches
 * Stripe and the card shows the fallback price), the same DATABASE_URL in this shell,
 * and PYTHON set to the backend's Python.
 */
import { createHmac } from "node:crypto";
import { execFileSync } from "node:child_process";
import path from "node:path";
import { expect, test, type APIRequestContext, type Page } from "@playwright/test";

const BACKEND = path.resolve(process.cwd(), "..", "backend");
const SECRET = process.env.STRIPE_WEBHOOK_SECRET ?? "whsec_e2e";
const PASSWORD = "Correct-Horse-42";
const EMAIL = "pro@b1.aptora.test";

function shell(code: string): string {
  const out = execFileSync(process.env.PYTHON ?? "python", ["manage.py", "shell", "-c", code], { cwd: BACKEND, encoding: "utf8" });
  return out.trim().split("\n").pop()!;
}

let userId = "";
// A fresh id each run: a canceled subscription id stays canceled for good (billing/webhooks.py).
const SUB = `sub_e2e_${Date.now()}`;
let seq = 0;

async function webhook(request: APIRequestContext, type: string, object: Record<string, unknown>, id = `evt_e2e_${Date.now()}_${++seq}`) {
  const body = JSON.stringify({ id, type, created: Math.floor(Date.now() / 1000) + seq, livemode: false, data: { object } });
  const t = Math.floor(Date.now() / 1000);
  const sig = createHmac("sha256", SECRET).update(`${t}.${body}`).digest("hex");
  const res = await request.post("/api/billing/webhook/", { data: body, headers: { "Content-Type": "application/json", "Stripe-Signature": `t=${t},v1=${sig}` } });
  expect(res.status()).toBe(200);
  return (await res.json()).result as string;
}

const subscription = (status: string, extra: Record<string, unknown> = {}) => ({
  id: SUB, object: "subscription", customer: "cus_e2e", status, cancel_at_period_end: false,
  current_period_end: Math.floor(Date.now() / 1000) + 30 * 86400, metadata: { user_id: userId }, ...extra,
});

test.beforeAll(() => {
  userId = shell(
    `from django.contrib.auth.models import User; from accounts.models import Profile; from accounts.consent import accept_terms; ` +
    `from learning.models import StudyProfile; from django.utils import timezone\n` +
    // Drop the old run's billing row first, so deleting the user doesn't ask Stripe to cancel anything.
    `from billing.models import Subscription; Subscription.objects.filter(user__email="${EMAIL}").delete()\n` +
    `User.objects.filter(email="${EMAIL}").delete()\n` +
    `u = User.objects.create_user(username="${EMAIL}", email="${EMAIL}", password="${PASSWORD}", first_name="Pat")\n` +
    `p = Profile.objects.create(user=u, role="student", email_verified=True); p.save(update_fields=accept_terms(p, 1, timezone.localdate().year - 17))\n` +
    `StudyProfile.objects.create(user=u, onboarded=True)\n` +
    `print(u.pk)`,
  );
});

async function signIn(page: Page) {
  await page.goto("/login");
  await page.getByLabel("Email").fill(EMAIL);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: /log in/i }).click();
  await page.waitForURL(/\/app\//);
}

test("checkout, webhook grants Pro, portal cancel keeps it to period end, period end removes it", async ({ page }) => {
  await signIn(page);
  await page.goto("/app/settings#subscription");
  const card = page.locator("#subscription");
  await expect(card).toContainText("Free plan.");
  await expect(card).toContainText("Pro is $25/month");
  await expect(card).toContainText("Your price stays $25/month while you stay subscribed.");

  // Stand-in for Stripe Checkout: send the browser straight back as a paid checkout would.
  let checkoutCalled = false;
  await page.route("**/api/billing/checkout/", async (route) => {
    checkoutCalled = true;
    await route.fulfill({ json: { url: "/app/settings?checkout=success#subscription" } });
  });
  await card.getByRole("button", { name: "Upgrade to Pro" }).click();
  await expect(card).toContainText("Pro turns on as soon as Stripe confirms");
  expect(checkoutCalled).toBe(true);
  // Nothing is granted until the webhook arrives.
  expect((await (await page.request.get("/api/billing/")).json()).pro).toBe(false);

  // A forged webhook is refused.
  const forged = await page.request.post("/api/billing/webhook/", {
    data: JSON.stringify({ id: "evt_forged", type: "customer.subscription.created", data: { object: subscription("active") } }),
    headers: { "Content-Type": "application/json", "Stripe-Signature": "t=1,v1=00" },
  });
  expect(forged.status()).toBe(400);

  expect(await webhook(page.request, "checkout.session.completed", { client_reference_id: userId, customer: "cus_e2e", subscription: SUB, metadata: { user_id: userId } })).toBe("applied");
  const created = `evt_e2e_created_${Date.now()}`;
  expect(await webhook(page.request, "customer.subscription.created", subscription("active"), created)).toBe("applied");
  // Pro unlocks immediately: the polling card picks it up.
  await expect(card).toContainText("Pro, $25/month.", { timeout: 15_000 });
  await expect(card).toContainText("Renews");
  expect((await (await page.request.get("/api/auth/me/")).json()).user.pro).toBe(true);

  // The same event again changes nothing.
  expect(await webhook(page.request, "customer.subscription.created", subscription("active"), created)).toBe("duplicate");

  // Cancelled in the portal: Pro stays until the period ends.
  expect(await webhook(page.request, "customer.subscription.updated", subscription("active", { cancel_at_period_end: true }))).toBe("applied");
  await page.reload();
  await expect(card).toContainText("Cancelled. Pro stays on until");
  expect((await (await page.request.get("/api/billing/")).json()).pro).toBe(true);

  // Period end: Stripe deletes the subscription and Pro goes away.
  expect(await webhook(page.request, "customer.subscription.deleted", subscription("canceled"))).toBe("applied");
  await page.reload();
  await expect(card).toContainText("Free plan.");
  expect((await (await page.request.get("/api/auth/me/")).json()).user.pro).toBe(false);
});
