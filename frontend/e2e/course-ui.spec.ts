/**
 * Course UI at 1280 and 375: every question kind answered with the mouse and again with only the keyboard,
 * one goal per simulator, the example lesson start to finish as a student, and one round of every game.
 * Fails on console errors and on horizontal scroll.
 *
 * Needs the dev servers (frontend 5173, backend 8000) and a local student account:
 *   E2E_EMAIL=… E2E_PASSWORD=… npx playwright test course-ui --project=chrome
 * The kinds and simulators run on /dev/course-kit (dev builds only). The lesson and the games run on their real
 * routes and save like a student's; the Obby runs on /dev/game-kit (its route opens once a day).
 * Without E2E_EMAIL and E2E_PASSWORD the signed-in tests are skipped, and a skip is not a pass.
 */
import { readFileSync } from "node:fs";
import { expect, test, type Locator, type Page } from "@playwright/test";
import { playGame, GAMES } from "./course-ui.bots";

const SIZES = [
  { name: "1280", width: 1280, height: 800 },
  { name: "375", width: 375, height: 812 },
] as const;

/** Console errors and page errors, checked at the end of every test. */
/** Games post per-skill results to the knowledge endpoint (Lane 6, #18). Until that's deployed it 404s, which the
 * game ignores, so the browser's log line for it isn't an error here; any other failure status still is. */
const KNOWLEDGE = "/api/knowledge/events/";

function watch(page: Page) {
  const errors: string[] = [];
  page.on("console", (m) => { if (m.type() === "error" && !m.location().url.includes(KNOWLEDGE)) errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("response", (r) => { if (r.url().includes(KNOWLEDGE) && r.status() >= 400 && r.status() !== 404) errors.push(`${KNOWLEDGE} ${r.status()}`); });
  return errors;
}

async function noSideScroll(page: Page) {
  const [scroll, width] = await page.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth]);
  expect(scroll, "horizontal scroll").toBeLessThanOrEqual(width);
}

async function login(page: Page) {
  const email = process.env.E2E_EMAIL;
  const password = process.env.E2E_PASSWORD;
  test.skip(!email || !password, "Set E2E_EMAIL and E2E_PASSWORD to a local student account");
  await page.goto("/login");
  await page.getByLabel("Email").fill(email!);
  await page.getByLabel("Password").fill(password!);
  await page.getByRole("button", { name: /log in/i }).click();
  await page.waitForURL(/\/(app|parent)\//);
}

const SLUGS: Record<string, string | undefined> = {
  "Tower defense": "tower-defense", "Kart race": "kart-race", "Boat race": "boat-race", "Boss level": "boss-level",
  "A or B": "a-or-b", "Beat Ace": "beat-ace", "Speed sprint": "speed-sprint", "Trap hunter": "trap-hunter",
};

/** Fixture labels by question id, so the walk below can pick the right driver for each check. */
const KIT = JSON.parse(readFileSync(new URL("../src/pages/dev/courseKit.fixtures.json", import.meta.url), "utf8")) as {
  questions: { label: string; q: { id: number; data: { items?: { id: number; text: string }[] } }; right: { order?: number[] } }[];
};
const LABEL = new Map(KIT.questions.map((x) => [x.q.id, x.label]));

// ---------- Question kinds ----------

type Via = "mouse" | "keyboard";
/** Press a control the way the student would: a click, or focus plus Enter (Space for radios and checkboxes). */
async function press(loc: Locator, via: Via) {
  if (via === "mouse") return loc.click();
  await loc.focus();
  const role = await loc.getAttribute("role");
  const type = await loc.getAttribute("type");
  await loc.page().keyboard.press(role === "radio" || type === "radio" || type === "checkbox" ? "Space" : "Enter");
}
async function times(loc: Locator, n: number, via: Via) {
  for (let i = 0; i < n; i++) await press(loc, via);
}

const ORDER_FIX = KIT.questions.find((x) => x.label === "order")!;
/** The order fixture's cards, first to last. */
const ORDER_TARGET = ORDER_FIX.right.order!.map((id) => ORDER_FIX.q.data.items!.find((x) => x.id === id)!.text);

/** One right answer per kind, from the example course's keys (see courseKit.fixtures.json). */
const ANSWER: Record<string, (card: Locator, via: Via) => Promise<void>> = {
  mcq: (c, via) => press(c.getByRole("radiogroup", { name: "Answer choices" }).getByRole("radio").nth(0), via),
  spr: async (c, via) => {
    const box = c.getByRole("textbox");
    if (via === "mouse") await box.fill("5");
    else { await box.focus(); await c.page().keyboard.type("5"); }
  },
  spot_mistake: (c, via) => press(c.getByRole("radiogroup", { name: "Solution lines" }).getByRole("radio").nth(3), via),
  // Sentences are visually hidden radios inside labels: the mouse clicks the sentence, the keyboard uses the radio.
  highlight: (c, via) => (via === "mouse" ? c.getByText(/When botanist Lena Ortiz/).click() : press(c.getByRole("radio", { name: /When botanist Lena Ortiz/ }), via)),
  tap_fix: async (c, via) => {
    await press(c.getByRole("button", { name: "in May, it", exact: true }), via);
    await press(c.getByRole("group", { name: "Choose a fix" }).getByRole("button", { name: "in May, and it", exact: true }), via);
  },
  order: async (c, via) => {
    // Sort from whatever order is on screen (a lesson shuffles per student): bring each card up to its step.
    const target = ORDER_TARGET;
    for (let i = 0; i < target.length; i++) {
      const now = (await c.locator('ol[aria-label="Cards in your order"] > li .font-display').allInnerTexts()).map((t) => t.trim());
      await times(c.getByRole("button", { name: `Move ${target[i]} up`, exact: true }), now.indexOf(target[i]) - i, via);
    }
  },
  graph_point: async (c, via) => {
    await press(c.getByRole("button", { name: /Your point/ }), via);
    await press(c.getByRole("button", { name: "Move right" }), via);
    await times(c.getByRole("button", { name: "Move down" }), 2, via);
  },
  graph_line: async (c, via) => {
    await press(c.getByRole("button", { name: /Point A/ }), via);
    await press(c.getByRole("button", { name: "Move left" }), via);
    await times(c.getByRole("button", { name: "Move up" }), 3, via);
    await press(c.getByRole("button", { name: /Point B/ }), via);
    await times(c.getByRole("button", { name: "Move right" }), 3, via);
    await press(c.getByRole("button", { name: "Move down" }), via);
  },
  graph_pick_graph: (c, via) => press(c.getByRole("radiogroup", { name: "Graphs" }).getByRole("radio").nth(1), via),
  match: async (c, via) => {
    for (const [l, r] of [[0, 2], [1, 0], [2, 3], [3, 1]]) {
      await press(c.locator("button[aria-pressed]:not([data-right])").nth(l), via);
      await press(c.locator(`button[data-right="${r}"]`), via);
    }
  },
};


/** Walks the example lesson the way a student would: read, answer every check right, finish. */
async function walkLesson(page: Page, shots?: string) {
  await page.goto("/app/lessons/course-kit-example");
  const footer = page.locator("footer").last();
  for (let n = 0; n < 60; n++) {
    await expect(footer).toBeVisible();
    if (shots) await page.screenshot({ path: `${shots}-${String(n).padStart(2, "0")}.png`, fullPage: true });
    await noSideScroll(page);
    const finish = footer.getByRole("button", { name: /Finish lesson/ });
    if (await finish.isVisible() && await finish.isEnabled()) {
      await finish.click();
      await expect(page.getByRole("heading", { name: /lesson complete|nice work|done/i }).first()).toBeVisible();
      return;
    }
    const submit = footer.getByRole("button", { name: "Submit answer" });
    const gate = footer.getByRole("button", { name: "Answer to continue" });
    if (await submit.isVisible() || await gate.isVisible()) {
      const card = page.locator("main [data-question]").last();
      const label = LABEL.get(Number(await card.getAttribute("data-question")));
      expect(label, "check question is in the course kit fixtures").toBeTruthy();
      await ANSWER[label!](card, "mouse");
      await footer.getByRole("button", { name: "Submit answer" }).click();
      await expect(page.getByText("Correct", { exact: true }).last(), `lesson check ${label}`).toBeVisible();
      continue; // the footer now offers Continue, or Finish on the last step
    }
    await footer.getByRole("button", { name: /^Continue/ }).click();
  }
  throw new Error("The lesson never offered Finish");
}

for (const size of SIZES) {
  test.describe(`course kit at ${size.name}`, () => {
    test.use({ viewport: { width: size.width, height: size.height }, actionTimeout: 10_000 });

    for (const via of ["mouse", "keyboard"] as const) {
      test(`every question kind, ${via}`, async ({ page }) => {
        const errors = watch(page);
        await page.goto("/dev/course-kit");
        for (const [kind, answer] of Object.entries(ANSWER)) {
          await press(page.getByRole("tab", { name: kind.replaceAll("_", " "), exact: true }), via);
          const card = page.locator(`[data-kit="live-${kind}"]`);
          await expect(card).toBeVisible();
          await answer(card, via);
          if (kind === "spr" && via === "keyboard") await page.keyboard.press("Enter");
          else await press(card.getByRole("button", { name: "Submit", exact: true }), via);
          await expect(card, kind).toHaveAttribute("data-result", "right");
          await noSideScroll(page);
        }
        expect(errors).toEqual([]);
      });
    }

    test("one goal per simulator", async ({ page }) => {
      const errors = watch(page);
      await page.goto("/dev/course-kit");
      const GOALS: [engine: string, goal: string, steps: [string, number][], checkbox?: number][] = [
        ["graph", "Pass through (0, 2)", [["Increase b, the y-intercept", 2]]],
        ["unit_circle", "Make sin and cos equal", [["45°", 1]]],
        ["geometry", "Make two angles equal", [["Move left, corner C", 10]]],
        ["sentence_builder", "Build any complete sentence", [["Add the rain stopped", 1], ["Add period", 1]]],
        ["passage_annotator", "Claim", [["Claim", 1], ["@0", 1], ["Check my marks", 1]]],
        ["data_explorer", "Pull the mean at least 5 below the median", [["Lower quiz 1 by 5", 7]]],
        ["number_line", "Start at −3 and land on 2", [["Decrease Start", 3], ["Increase Move", 1]]],
        ["balance", "Get the x boxes alone on one side", [["Both sides", 1], ["Take away x", 1], ["Take away 1", 2]]],
        ["percent_bar", "Find 15% of 60", [["Decrease Percent", 4], ["Decrease Whole", 1]]],
        ["function_machine", "Make f(4) = 11", [["Increase Then add", 2], ["Feed it in", 1]]],
        ["shape", "Make an area of 24", [["Increase Width", 3]]],
      ];
      for (const [engine, goal, steps] of GOALS) {
        const sim = page.locator(`[data-kit="sim-${engine}"]`);
        await sim.scrollIntoViewIfNeeded();
        for (const [label, n] of steps) {
          const control = label.startsWith("@") ? sim.getByRole("checkbox").nth(Number(label.slice(1))) : sim.getByRole("button", { name: label, exact: true });
          await times(control, n, label.startsWith("@") ? "keyboard" : "mouse");
        }
        await expect(sim.getByRole("listitem").filter({ hasText: goal }).first(), `${engine}: ${goal}`).toContainText("Done");
      }
      await noSideScroll(page);
      expect(errors).toEqual([]);
    });

    test("a student does the example lesson", async ({ page }) => {
      const errors = watch(page);
      await login(page);
      await walkLesson(page, process.env.WALK_SHOTS ? `${process.env.WALK_SHOTS}-${size.width}` : undefined);
      expect(errors).toEqual([]);
    });

    for (const game of GAMES) {
      test(`one round of ${game}`, async ({ page }) => {
        test.setTimeout(300_000);
        const errors = watch(page);
        await login(page);
        const slug = SLUGS[game];
        if (slug) {
          // The real route, so the round is saved by the server like a student's.
          const saved = page.waitForResponse((r) => r.url().includes(`/games/${slug}/rounds/`) && r.request().method() === "POST", { timeout: 290_000 });
          await page.goto(`/app/games/${slug}`);
          await playGame(page, game);
          expect((await saved).status(), `${game} round saved`).toBe(200);
        } else {
          // The Obby's route opens once a day after the goal (covered by test_obby_gate), so the run is played here.
          await page.goto("/dev/game-kit");
          await page.getByRole("button", { name: game, exact: true }).click();
          await playGame(page, game);
        }
        await noSideScroll(page);
        expect(errors).toEqual([]);
      });
    }
  });
}
