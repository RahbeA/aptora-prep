import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";
import { login } from "./helpers";

// N2 accessibility audit: axe (WCAG 2.0/2.1 A and AA rules) on the main public and app pages, on a phone and a
// laptop. Fails on serious or critical violations; moderate and minor ones are printed for the backlog.
// Needs Django with DEBUG on and `load_content`, `load_act_forms --form A01` and `seed_demo_students` run.
const WIDTHS = [375, 1280];
const BLOCKING = new Set(["serious", "critical"]);
// Brand blue #3478F6 as text on white is 4.07:1, just under AA's 4.5:1. Fixing it means changing a brand colour,
// which is Rahbe's call (listed in the N2 PR), so those nodes are printed but don't fail the run.
const BRAND_BLUE = "#3478f6";
const STUDENT = "dx1.strong@aptora.test";
const NEW_STUDENT = "dx1.skip@aptora.test"; // not onboarded yet
const PARENT = "dx1.parent@aptora.test";

async function csrf(page: Page) {
  const cookies = await page.context().cookies();
  return cookies.find((c) => c.name === "csrftoken")?.value || "";
}

async function post(page: Page, url: string, data: object) {
  const res = await page.request.post(url, {
    headers: { "X-CSRFToken": await csrf(page), "Content-Type": "application/json" },
    data,
  });
  expect(res.ok(), `${url} ${res.status()} ${await res.text()}`).toBeTruthy();
  return res.json();
}

async function audit(page: Page, name: string) {
  await page.waitForLoadState("load");
  await page.locator("main, [role=main], h1").first().waitFor({ timeout: 60_000 }).catch(() => {});
  await page.waitForTimeout(800); // let data-driven sections render
  const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
  const lines = results.violations.map((v) => {
    const nodes = v.nodes.slice(0, 25).map((n) => {
      const data = n.any[0]?.data as { fgColor?: string; bgColor?: string; contrastRatio?: number } | undefined;
      const colors = data?.fgColor ? ` [${data.fgColor} on ${data.bgColor} = ${data.contrastRatio}]` : "";
      return `${n.target.join(" ")}${colors} ${n.html.slice(0, 90)}`;
    });
    return `${v.impact} ${v.id} (${v.nodes.length}): ${v.help}\n    ${nodes.join("\n    ")}`;
  });
  if (lines.length) console.log(`[a11y] ${name}\n  ${lines.join("\n  ")}`);
  const blocking = results.violations
    .filter((v) => BLOCKING.has(v.impact || ""))
    .map((v) => ({ ...v, nodes: v.nodes.filter((n) => !(v.id === "color-contrast" && (n.any[0]?.data as { fgColor?: string })?.fgColor === BRAND_BLUE)) }))
    .filter((v) => v.nodes.length);
  expect.soft(blocking.map((v) => `${v.id}: ${v.help}`), name).toEqual([]);
}

const LESSON = "act-comma-splices"; // a live lesson from load_content

for (const width of WIDTHS) {
  test.describe(`a11y at ${width}px`, () => {
    test.beforeEach(async ({ page }) => {
      test.setTimeout(180_000); // the dev server compiles app chunks on first load
      await page.setViewportSize({ width, height: 900 });
    });

    test("public pages", async ({ page }) => {
      for (const [name, url] of [["landing", "/"], ["home preview", "/preview/home"], ["sign-up", "/signup"], ["pricing", "/pricing"]]) {
        await page.goto(url);
        await audit(page, `${name} @${width}`);
      }
    });

    test("onboarding", async ({ page }) => {
      await login(page, NEW_STUDENT);
      await page.goto("/app/onboarding");
      await audit(page, `onboarding @${width}`);
    });

    test("student pages", async ({ page }) => {
      await login(page, STUDENT);
      await page.goto("/app/dashboard");
      await audit(page, `home hub @${width}`);

      await page.goto(`/app/lessons/${LESSON}`);
      await audit(page, `lesson @${width}`);

      const session = await post(page, "/api/learning/practice/sessions/", { mode: "pick" });
      await page.goto(`/app/practice/session/${session.id}`);
      await audit(page, `practice session @${width}`);

      const run = await post(page, "/api/learning/act-tests/start/", { form: "A01", section: "act-math" });
      await page.goto(`/app/act-test/${run.id}`);
      await audit(page, `test runner intro @${width}`);
      const start = page.getByTestId("start-section");
      if (await start.isVisible().catch(() => false)) {
        await start.click();
        await audit(page, `test runner question @${width}`);
      }
      await post(page, `/api/learning/act-tests/${run.id}/submit-section/`, { section: "act-math" });
      await page.goto(`/app/act-test/${run.id}/results`);
      await audit(page, `score report @${width}`);
    });

    test("parent overview", async ({ page }) => {
      await login(page, PARENT);
      await page.goto("/parent/dashboard");
      await audit(page, `parent overview @${width}`);
    });
  });
}

// Keyboard only: Tab until `target` has focus, so every control on the way must be reachable in tab order.
async function tabTo(page: Page, target: ReturnType<Page["locator"]>, max = 120) {
  const handle = await target.elementHandle({ timeout: 15_000 });
  for (let n = 0; n < max; n++) {
    if (await page.evaluate((el) => document.activeElement === el, handle)) return;
    await page.keyboard.press("Tab");
  }
  throw new Error("Never reached the control with Tab");
}

// Answer the current question step and submit it with the keyboard alone.
async function answerByKeyboard(page: Page) {
  const choice = page.locator("main article").getByRole("radio").or(page.locator("main article button[aria-pressed]")).first();
  await tabTo(page, choice);
  await page.keyboard.press("Space");
  await expect.poll(() => choice.evaluate((el) => el.getAttribute("aria-checked") || el.getAttribute("aria-pressed"))).toBe("true");
  const submit = page.getByRole("button", { name: "Submit answer" });
  await expect(submit).toBeEnabled();
  await tabTo(page, submit);
  await page.keyboard.press("Enter");
}

test.describe("keyboard only", () => {
  test.beforeEach(async ({ page }) => {
    test.setTimeout(180_000);
    await page.setViewportSize({ width: 1280, height: 900 });
  });

  test("a lesson's knowledge check can be reached, answered and submitted", async ({ page }) => {
    await login(page, STUDENT);
    await page.goto(`/app/lessons/${LESSON}`);
    const stepText = page.getByRole("contentinfo").getByText(/^Step \d+ of \d+/);
    for (let n = 0; n < 8; n++) {
      await expect(stepText).toBeVisible();
      if (/Knowledge check/.test(await stepText.innerText())) break;
      const before = await stepText.innerText();
      if (await page.getByRole("button", { name: "Answer to continue" }).isVisible()) await answerByKeyboard(page);
      const next = page.getByRole("button", { name: /^Continue/ });
      await expect(next).toBeEnabled();
      await tabTo(page, next);
      await page.keyboard.press("Enter");
      await expect(stepText).not.toHaveText(before);
    }
    await expect(stepText).toContainText("Knowledge check");
    await answerByKeyboard(page);
    // Graded: either it passed (the lesson can move on) or, after a miss, "Got it, continue" (Retry for typed answers).
    await expect(page.getByRole("button", { name: /Retry|Got it|Finish lesson|Continue/ }).first()).toBeVisible();
    await audit(page, "lesson check, graded");
  });

  test("the test runner can be started, answered, navigated and submitted", async ({ page }) => {
    await login(page, STUDENT);
    const run = await post(page, "/api/learning/act-tests/start/", { form: "A01", section: "act-reading" });
    // Close the sitting afterwards so a rerun starts fresh instead of resuming it.
    try {
      await page.goto(`/app/act-test/${run.id}`);
      await runnerByKeyboard(page);
    } finally {
      await post(page, `/api/learning/act-tests/${run.id}/submit-section/`, { section: "act-reading" });
    }
  });
});

async function runnerByKeyboard(page: Page) {
  const start = page.getByTestId("start-section");
  await tabTo(page, start);
  await page.keyboard.press("Enter");
  await expect(page.getByTestId("question-number")).toHaveText(/Question 1 of/);

  const first = page.getByRole("radiogroup", { name: "Answer" }).getByRole("radio").first();
  await tabTo(page, first);
  await page.keyboard.press("Space");
  await expect(first).toHaveAttribute("aria-checked", "true");

  await tabTo(page, page.getByTestId("flag"));
  await page.keyboard.press("Enter");
  await expect(page.getByTestId("flag")).toHaveAttribute("aria-pressed", "true");

  await tabTo(page, page.getByTestId("next-q"));
  await page.keyboard.press("Enter");
  await expect(page.getByTestId("question-number")).toHaveText(/Question 2 of/);

  await tabTo(page, page.getByTestId("submit-section"));
  await page.keyboard.press("Enter");
  const dialog = page.getByRole("dialog");
  await expect(dialog).toBeVisible();
  await audit(page, "test runner submit dialog");
  // Focus must be inside the dialog, and Escape must close it without submitting.
  expect(await dialog.evaluate((d) => d.contains(document.activeElement))).toBeTruthy();
  await page.keyboard.press("Escape");
  await expect(dialog).toBeHidden();
  await expect(page.getByTestId("question-number")).toHaveText(/Question 2 of/);
}
