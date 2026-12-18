/**
 * #55: /pay with sessionStorage blocked (Safari private mode, strict privacy settings). The API is mocked with
 * page.route, so only the Vite front end is needed. The token must survive React running the state initializer
 * twice in development (StrictMode), and a return from Checkout without the token still gets a thanks page.
 */
import { expect, test, type Page } from "@playwright/test";

const TOKEN = "Tok_e2e_storage_blocked_123456";
const user = { first_name: "Pat", name: "Pat", email: "pat@example.test", role: "parent", grade: "", email_verified: true,
  joined: "2026-12-01", prefs: {} };
const preview = { status: "open", is_parent: true, available: true, price: { amount: 2900, currency: "usd", interval: "month" },
  student: "Sam", note: "", student_has_pro: false, can_pay: true };

async function blockStorage(page: Page) {
  await page.addInitScript(() => {
    const deny = () => { throw new DOMException("blocked", "SecurityError"); };
    Object.defineProperty(window, "sessionStorage", { get: deny, configurable: true });
    Object.defineProperty(window, "localStorage", { get: deny, configurable: true });
  });
  await page.route("**/api/auth/me/", (r) => r.fulfill({ json: { user } }));
}

test("the pay token survives blocked storage", async ({ page }) => {
  await blockStorage(page);
  const sent: string[] = [];
  await page.route("**/api/billing/pay/preview/", async (r) => {
    sent.push(JSON.parse(r.request().postData() ?? "{}").token);
    await r.fulfill({ json: preview });
  });
  await page.goto(`/pay#t=${TOKEN}`);
  await expect(page.getByRole("heading", { name: "Sam asked you to pay for Aptora Pro" })).toBeVisible();
  expect(new URL(page.url()).hash).toBe(""); // out of the URL
  expect(sent.length).toBeGreaterThan(0);
  expect(new Set(sent)).toEqual(new Set([TOKEN]));
});

test("back from Checkout without the token shows thanks, not 'open the link again'", async ({ page }) => {
  await blockStorage(page);
  await page.goto("/pay?checkout=success");
  await expect(page.getByRole("heading", { name: "Thanks!" })).toBeVisible();
  await expect(page.getByRole("link", { name: "parent settings" })).toBeVisible();
  await expect(page.getByText("Open the link again")).toHaveCount(0);
});
