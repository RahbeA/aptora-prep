import fs from "node:fs";
import path from "node:path";
import { expect, type Page } from "@playwright/test";

export const PASSWORD = "Aptora-demo-77";
const ROOT = path.resolve(process.cwd(), "..");
const ART = path.join(ROOT, "e2e", "artifacts");

/** The page doesn't scroll sideways (T8: nothing wider than a 1366px Chromebook screen). */
export async function noSideScroll(page: Page) {
  await expect
    .poll(() => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth), {
      message: "the page scrolls sideways",
    })
    .toBeLessThanOrEqual(0);
}

export function shot(page: Page, scenario: string, name: string) {
  const dir = path.join(ART, scenario);
  fs.mkdirSync(dir, { recursive: true });
  return page.screenshot({ path: path.join(dir, `${name}.png`), fullPage: true });
}

export async function debug(page: Page, action: "answers" | "expire") {
  const id = await attemptId(page);
  const url = `/api/learning/act-diagnostic/${id}/debug/`;
  const res =
    action === "expire"
      ? await page.request.post(url, {
          headers: { "X-CSRFToken": await csrf(page), "Content-Type": "application/json" },
          data: {},
        })
      : await page.request.get(url);
  const text = await res.text();
  try {
    return JSON.parse(text);
  } catch {
    throw new Error(`debug ${action} ${res.status()} ${text.slice(0, 120)}`);
  }
}

export async function login(page: Page, email: string, resetDx = false) {
  await page.goto("/login");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: /log in/i }).click();
  await page.waitForURL(/\/(app|parent)\//);
  if (resetDx) {
    await page.request.post("/api/learning/act-diagnostic/reset/", {
      headers: { "X-CSRFToken": await csrf(page), "Content-Type": "application/json" },
      data: {},
    });
  }
}

export async function logout(page: Page) {
  await page.getByRole("button", { name: /log out|sign out/i }).click({ timeout: 3000 }).catch(async () => {
    await page.goto("/login");
    const res = await page.request.post("/api/auth/logout/", { headers: { "X-CSRFToken": await csrf(page) } });
    void res;
    await page.goto("/login");
  });
}

function csrf(page: Page) {
  return page.context().cookies().then((c) => c.find((x) => x.name === "csrftoken")?.value || "");
}

export async function onboardAct(page: Page, exam: "act" | "sat" | "both" = "act") {
  await page.waitForURL(/onboarding/);
  await page.getByRole("radio", { name: exam === "act" ? "ACT" : exam === "sat" ? "SAT" : "Both" }).click();
  await page.getByRole("button", { name: "Continue" }).click();
  await page.getByRole("button", { name: "Continue" }).click();
  await page.getByRole("button", { name: "Continue" }).click();
}

async function dismissTransition(page: Page) {
  const cont = page.getByRole("button", { name: "Continue" });
  if (await cont.isVisible().catch(() => false)) await cont.click();
  // Each ACT section opens on an intro screen; its clock starts on "Start section".
  const start = page.getByTestId("start-section");
  if (await start.isVisible().catch(() => false)) {
    await start.click();
    await expect(page.getByTestId("timer")).toBeVisible();
  }
}

export async function answerModule(page: Page, email: string, mode: "right" | "wrong" | "example" | "blank" | "rush", example?: Record<string, { choice: number | null; guessed?: boolean }>, via: "api" | "ui" = "api") {
  await dismissTransition(page);
  const data = (await debug(page, "answers")) as { module: string; questions: { id: number; num: number; origin: string; answer: number; n_choices: number }[] };
  if (!data.questions?.length) return data.module || "";
  const id = await attemptId(page);
  const token = await csrf(page);
  for (let i = 0; i < data.questions.length; i++) {
    const q = data.questions[i];
    let idx: number | null = q.answer;
    let guessed = false;
    let time_ms = 20_000;
    if (mode === "wrong") idx = q.answer === 0 ? 1 : 0;
    if (mode === "blank") idx = null;
    if (mode === "rush") {
      idx = q.answer === 0 ? 1 : 0;
      time_ms = 800;
    }
    if (mode === "example" && example) {
      const row = example[q.origin];
      idx = row?.choice ?? null;
      guessed = !!row?.guessed;
      time_ms = 15_000;
    }
    if (via === "ui") {
      const group = page.getByRole("radiogroup", { name: "Answer" });
      await expect(group).toBeVisible({ timeout: 20_000 });
      if (idx != null) await group.getByRole("radio").nth(idx).click();
      if (guessed) await page.getByTestId("guessed").click();
      if (i < data.questions.length - 1) await page.getByTestId("next-q").click();
    } else {
      await page.request.put(`/api/learning/act-diagnostic/${id}/answer/`, {
        data: { question: q.id, choice: idx, guessed, flagged: false, time_ms },
        headers: { "X-CSRFToken": token, "Content-Type": "application/json" },
      });
    }
  }
  if (via === "api") await page.reload();
  await dismissTransition(page);
  return data.module;
}

export async function attemptId(page: Page) {
  const res = await page.request.post("/api/learning/act-diagnostic/start/", {
    headers: { "X-CSRFToken": await csrf(page), "Content-Type": "application/json" },
    data: {},
  });
  const text = await res.text();
  let j: { id?: number };
  try {
    j = JSON.parse(text);
  } catch {
    throw new Error(`start ${res.status()} ${text.slice(0, 120)}`);
  }
  if (!j.id) throw new Error(`start missing id ${res.status()} ${text.slice(0, 200)}`);
  return j.id;
}

export async function submitModule(page: Page) {
  const btn = page.getByTestId("submit-module");
  if (await btn.isVisible().catch(() => false)) {
    await btn.click({ timeout: 8000 });
    await page.getByTestId("confirm-submit").click({ timeout: 8000 });
  } else {
    const id = await attemptId(page);
    await page.request.post(`/api/learning/act-diagnostic/${id}/submit-module/`, {
      headers: { "X-CSRFToken": await csrf(page), "Content-Type": "application/json" },
      data: {},
    });
    await page.reload();
  }
  await dismissTransition(page);
}

export async function sitDiagnostic(
  page: Page,
  email: string,
  opts: { math1: "right" | "wrong"; science: boolean; rest?: "right" | "wrong" | "example"; example?: Record<string, { choice: number | null; guessed?: boolean }> },
) {
  await page.waitForURL(/act-diagnostic/);
  // E
  await answerModule(page, email, opts.rest === "example" ? "example" : "right", opts.example);
  await submitModule(page);
  // M1
  await answerModule(page, email, opts.rest === "example" ? "example" : opts.math1 === "right" ? "right" : "wrong", opts.example);
  await submitModule(page);
  // M2
  await answerModule(page, email, opts.rest === "example" ? "example" : opts.math1 === "right" ? "right" : "wrong", opts.example);
  await submitModule(page);
  // R
  await answerModule(page, email, opts.rest === "example" ? "example" : "right", opts.example);
  await submitModule(page);
  if (await page.getByTestId("include-science").isVisible().catch(() => false)) {
    await page.getByTestId(opts.science ? "include-science" : "skip-science").click();
    if (opts.science) {
      await answerModule(page, email, opts.rest === "example" ? "example" : "right", opts.example);
      await submitModule(page);
    }
  }
  await page.waitForURL(/results/);
}

export async function assertResultsMatchApi(page: Page) {
  const m = page.url().match(/results\/(\d+)/);
  expect(m).toBeTruthy();
  const res = await page.request.get(`/api/learning/act-diagnostic/${m![1]}/results/`);
  const json = await res.json();
  const est = json.result.composite.estimate;
  const range = json.result.composite.range;
  await expect(page.getByTestId("composite-score")).toContainText(String(est));
  await expect(page.getByTestId("composite-range")).toContainText(`Likely between ${range[0]} and ${range[1]}`);
  const secs = json.result.sections;
  for (const k of ["english", "math", "reading"] as const) {
    if (secs[k]?.estimate != null) {
      await expect(page.getByTestId(`section-${k}-score`)).toHaveText(String(secs[k].estimate));
      await expect(page.getByTestId(`section-${k}`)).not.toHaveText(/\d+[–-]\d+/);
    }
  }
  for (const p of json.result.priorities.focus_first) {
    await expect(page.getByTestId("priorities")).toContainText(p.label);
    await expect(page.getByTestId("priorities")).toContainText(String(p.est_section_gain));
  }
  return json;
}
