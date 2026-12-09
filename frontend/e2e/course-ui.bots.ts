/**
 * Bots that play one round of each game on /dev/game-kit. They read the questions from the games' own content
 * files and press the buttons a student would.
 */
import { expect, type Page } from "@playwright/test";

export const GAMES = ["Tower defense", "Kart race", "Boat race", "Boss level", "A or B", "Beat Ace", "Speed sprint", "Trap hunter", "Ace’s Obby"] as const;
export type GameName = (typeof GAMES)[number];

export async function playGame(page: Page, game: GameName) {
  if (game === "Ace’s Obby") return playObby(page);
  await page.evaluate(runBot, game);
  await expect(page.getByRole("button", { name: "All games" })).toBeVisible({ timeout: 280_000 });
}

/** Holds right and jumps every half second until the minute is up. */
async function playObby(page: Page) {
  await page.getByRole("button", { name: "Start running" }).click();
  await page.keyboard.down("ArrowRight");
  const end = Date.now() + 75_000;
  while (Date.now() < end && !(await page.getByRole("button", { name: "Back to studying" }).isVisible())) {
    await page.keyboard.press("Space");
    await page.waitForTimeout(500);
  }
  await page.keyboard.up("ArrowRight");
  await expect(page.getByRole("button", { name: "Back to studying" })).toBeVisible();
}

type Q = { text: string; options: string[]; answer: number };
type TrapQ = Q & { trap: number; trapOption: number };
type Work = { text: string; fix: string };

/** Runs in the page. Resolves once the finish screen is up. */
async function runBot(game: string): Promise<void> {
  // An indirect eval keeps the test runner from rewriting import() into require().
  const load = (path: string) => (0, eval)(`import("${path}")`) as Promise<unknown>;
  const C = (await load("/src/games/content.ts")) as {
    TOWER_QUESTIONS: TrapQ[]; KART_QUESTIONS: Q[]; KART_SHORTCUTS: Q[]; BOAT_QUESTIONS: Q[]; BOSS_QUESTIONS: Q[]; BOSS_FINAL: Q; TRAPS: { name: string }[];
  };
  const K = (await load("/src/games/quick.ts")) as {
    A_OR_B: Q[]; SPRINT: Q[][]; BEAT_ACE: (Q & { ace: number; trap: string; work: Work[] })[];
    TRAP_HUNT: { trap: string; work: Work[] }[]; trapName: (c: string) => string;
  };
  const all: Q[] = [...C.TOWER_QUESTIONS, ...C.KART_QUESTIONS, ...C.KART_SHORTCUTS, ...C.BOAT_QUESTIONS, ...C.BOSS_QUESTIONS, C.BOSS_FINAL, ...K.SPRINT.flat()];
  const buttons = () => [...document.querySelectorAll<HTMLButtonElement>("main button, button")].filter((b) => !b.disabled);
  const byText = (t: string) => buttons().find((b) => b.innerText.trim() === t || b.innerText.trim().startsWith(t));
  const lastLine = (b: HTMLElement) => b.innerText.trim().split("\n").pop()!.trim();
  const finished = () => buttons().some((b) => b.innerText.trim() === "All games");
  let n = 0;
  let lastTower: TrapQ | null = null;

  const step = () => {
    const text = document.body.innerText;
    const start = buttons().find((b) => /^Start/.test(b.innerText.trim()));
    if (start) return start.click();
    if (game === "A or B") {
      const pair = [...document.querySelectorAll<HTMLButtonElement>('button[aria-label^="A:"],button[aria-label^="B:"]')];
      if (pair.length !== 2 || pair[0].getAttribute("aria-disabled") === "true") return;
      const prompt = (document.querySelector(".bg-navy .font-display") as HTMLElement | null)?.innerText ?? "";
      const q = K.A_OR_B.find((x) => x.text === prompt);
      const opts = pair.map((b) => b.getAttribute("aria-label")!.slice(3).split(",")[0]);
      const i = q ? Math.max(0, opts.indexOf(q.options[q.answer])) : 0;
      window.dispatchEvent(new KeyboardEvent("keydown", { key: i ? "ArrowRight" : "ArrowLeft", bubbles: true }));
      return;
    }
    if (game === "Beat Ace") {
      const work = [...document.querySelectorAll<HTMLElement>('section[aria-label="Ace’s work"] .font-display > span')].map((s) => s.innerText.split("\n")[0]);
      const r = K.BEAT_ACE.find((x) => x.work[0].text === work[1]);
      if (/Which trap did Ace fall for/.test(text) && r) return byText(K.trapName(r.trap))?.click();
      if (/Ace is wrong/.test(text) && r) return buttons().find((b) => b.innerText.split("\n").includes(r.options[r.answer]))?.click();
      return (byText("Next round") ?? byText("See results"))?.click();
    }
    if (game === "Trap hunter") {
      const first = (document.querySelector('section[aria-label="A student’s work"] .font-display > span:nth-child(2)') as HTMLElement | null)?.innerText.split("\n")[0];
      const h = K.TRAP_HUNT.find((x) => x.work[0].text === first);
      const next = byText("Next") ?? byText("See results");
      if (next) return next.click();
      if (h) return byText(K.trapName(h.trap))?.click();
      return;
    }
    const trapAsk = text.match(/Someone answered (.+?)\. What went wrong/);
    if (trapAsk) {
      const tq = C.TOWER_QUESTIONS.find((x) => x.options[x.trapOption] === trapAsk[1] && (!lastTower || x === lastTower)) ?? C.TOWER_QUESTIONS.find((x) => x.options[x.trapOption] === trapAsk[1]);
      if (tq) return byText(C.TRAPS[tq.trap].name)?.click();
    }
    const q = all.filter((x) => text.includes(x.text)).sort((a, b) => b.text.length - a.text.length)[0];
    if (q) {
      if ((C.TOWER_QUESTIONS as Q[]).includes(q)) lastTower = q as TrapQ;
      // Speed sprint: miss every fourth answer so a streak never reaches five and the clock still runs out.
      const open = buttons().some((x) => lastLine(x) === q.options[q.answer]);
      if (open) n++;
      const miss = game === "Speed sprint" && open && n % 4 === 0;
      const b = buttons().find((x) => (miss ? lastLine(x) !== q.options[q.answer] && /^[A-D]\n/.test(x.innerText.trim()) : lastLine(x) === q.options[q.answer]));
      if (b) return b.click();
    }
    const go = buttons().find((b) => /^(Start|Next|Continue|Keep going|Take the shortcut|Go|Race|Fight|Play)/.test(b.innerText.trim()) && !/again/i.test(b.innerText));
    go?.click();
  };

  await new Promise<void>((resolve) => {
    const id = setInterval(() => {
      if (finished()) { clearInterval(id); resolve(); return; }
      step();
    }, 450);
  });
}
