/**
 * SAT-DX1, the adaptive SAT diagnostic (T-satdx-harden): start, answer, eliminate a choice, reload with the
 * server's clock intact, and the calculator on Math only.
 * Needs a DEBUG backend with content, the SAT diagnostic and the demo accounts (`load_content`,
 * `load_sat_diagnostic`, `seed_demo_students`).
 *
 * The Desmos button only shows when Vite was started with VITE_DESMOS_API_KEY. Never use the real key here:
 * start Vite with a placeholder (VITE_DESMOS_API_KEY=e2e-placeholder npx vite ...) and run this spec with
 * E2E_DESMOS_STUB=1 to check the button is on Math. Without it the spec checks the button stays hidden.
 */
import { expect, test, type Page } from "@playwright/test";
import { login } from "./helpers";

const EMAIL = process.env.E2E_SAT_DX_EMAIL || "dx1.satrunner@aptora.test";
const STUBBED = process.env.E2E_DESMOS_STUB === "1";

const csrf = (page: Page) => page.context().cookies().then((c) => c.find((x) => x.name === "csrftoken")?.value || "");

/** A fresh SAT-DX1 sitting on module 1: any open one is submitted first (through the API). */
async function freshSitting(page: Page) {
  const headers = { "X-CSRFToken": await csrf(page), "Content-Type": "application/json" };
  for (let k = 0; k < 2; k++) {
    const res = await page.request.post("/api/learning/diagnostic/start/", { headers, data: { exam: "sat" } });
    expect(res.status()).toBe(201);
    const { id } = await res.json();
    const state = await (await page.request.get(`/api/learning/attempts/${id}/`)).json();
    if (state.module?.code === "RW1" && !state.module.started) return id as number;
    for (let m = 0; m < 4; m++) {
      const done = await (await page.request.post(`/api/learning/attempts/${id}/submit/`, { headers, data: {} })).json();
      if (done.done) break;
    }
  }
  throw new Error("couldn't open a fresh SAT diagnostic");
}

const seconds = (t: string | null) => {
  const [m, s] = (t || "").trim().split(":").map(Number);
  return m * 60 + s;
};

async function finishModule(page: Page) {
  await page.getByRole("button", { name: /^Question \d+ of \d+$/ }).click();
  await page.getByRole("button", { name: "Go to review page" }).click();
  await page.getByRole("contentinfo").getByRole("button", { name: "Next module" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Next module" }).click();
  await expect(page.getByTestId("module-intro")).toBeVisible();
}

test("SAT-DX1: answer, eliminate, reload with the clock intact, calculator on Math only", async ({ page }) => {
  test.setTimeout(180_000);
  await login(page, EMAIL);
  const id = await freshSitting(page);
  await page.goto(`/app/assessments/${id}`);

  // Module 1 (Reading and Writing) opens on its intro; its clock hasn't started.
  await expect(page.getByTestId("module-intro")).toContainText("Reading and Writing");
  await expect(page.getByTestId("calculator-toggle")).toHaveCount(0);
  await page.getByRole("button", { name: "Start module 1" }).click();
  const timer = page.getByRole("timer");
  await expect(timer).toBeVisible();
  // No calculator on Reading and Writing.
  await expect(page.getByTestId("calculator-toggle")).toHaveCount(0);

  // Answer question 1, then strike out another choice with the eliminator.
  const group = page.getByRole("radiogroup", { name: "Answer" });
  await group.getByRole("radio").first().click();
  await expect(group.getByRole("radio").first()).toHaveAttribute("aria-checked", "true");
  await page.getByTestId("eliminate-2").click();
  await expect(page.getByTestId("choice-2")).toHaveAttribute("data-eliminated", "true");
  // Striking the chosen answer clears it; choosing a struck one brings it back.
  await page.getByTestId("eliminate-0").click();
  await expect(group.getByRole("radio").first()).toHaveAttribute("aria-checked", "false");
  await group.getByRole("radio").nth(1).click();
  await expect(group.getByRole("radio").nth(1)).toHaveAttribute("aria-checked", "true");

  // Let the clock run and the autosave land, then reload: the answer, the eliminations and the time are kept.
  await page.waitForTimeout(3_000);
  await expect.poll(async () => (await (await page.request.get(`/api/learning/attempts/${id}/`)).json()).answers).not.toEqual({});
  const before = seconds(await timer.textContent());
  expect(before).toBeLessThan(8 * 60);
  await page.reload();
  await expect(timer).toBeVisible();
  const after = seconds(await timer.textContent());
  expect(after).toBeLessThanOrEqual(before);
  expect(before - after).toBeLessThan(15); // the server's clock: no reset to the full time, no big jump
  await expect(group.getByRole("radio").nth(1)).toHaveAttribute("aria-checked", "true");
  await expect(page.getByTestId("choice-2")).toHaveAttribute("data-eliminated", "true");
  await expect(page.getByTestId("choice-0")).toHaveAttribute("data-eliminated", "true");

  // Reading and Writing module 2, then Math module 1.
  await finishModule(page);
  await expect(page.getByTestId("module-intro")).toContainText("Reading and Writing");
  await page.getByRole("button", { name: "Start module 2" }).click();
  await expect(page.getByTestId("calculator-toggle")).toHaveCount(0);
  await finishModule(page);
  await expect(page.getByTestId("module-intro")).toContainText("Math");
  await page.getByRole("button", { name: "Start module 3" }).click();
  await expect(timer).toBeVisible();
  if (STUBBED) await expect(page.getByTestId("calculator-toggle")).toBeVisible();
  else await expect(page.getByTestId("calculator-toggle")).toHaveCount(0); // no key: the calculator hides
});
