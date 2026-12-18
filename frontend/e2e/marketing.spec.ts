import { expect, test, type Page } from "@playwright/test";

// Launch pricing and copy on the public pages (P1). No backend needed.
const KY = "Every Kentucky public junior takes the ACT in March 2027";
const pages = ["/", "/pricing", "/preview/home", "/faq", "/parents", "/about", "/act", "/sat", "/blog", "/diagnostics", "/privacy", "/no-such-page"];
// Claims that were on these pages and don't match the code (P1, P1b). Matched on whole words against the page text,
// after removing the true sentences below, so honest copy ("There's no free trial") never trips them.
const allowed = [/there's no free trial/gi, /is there a free trial\?/gi, /no (free )?trial/gi];
const falseClaims: RegExp[] = [
  /\btrial\b/i, /\bFamily\b/, /\bPremium\b/, /\bAI tutor\b/i, /tutor conversation/i, /Ask Ace chats/i, /\btutor (conversations|chats)\b/i, /\bhint at a time\b/i,
  /\bcarry (your )?mastery\b/i, /\bcount toward both\b/i, /\bfirst unit of every course\b/i, /\b20 practice questions\b/i,
  /\bsecond example\b/i, /\b188\b/, /\b3,400\+/, /\b2,800\+/, /\bretake section tests\b/i, /Science and Writing optional/, /\bis on track\b/i,
  /\bnext week's plan\b/i, /\ball four sections\b/i, /\bdomain-level results\b/i, /\bfull-length practice exams\b/i, /\bScience passages in the real format\b/i, /\bAptora username\b/i, /\bMost students choose\b/i, /\brefund/i, /\$19\b|\$29\b/,
];

/** Every text node in the body, joined with spaces so words in neighbouring elements stay apart (textContent
 * glues them, which hides "...<li>Ask about our 7-day trial</li>" from \b). Unlike innerText this also reads
 * collapsed content such as closed FAQ answers. */
async function falseClaimsOn(page: Page) {
  await expect(page.locator("h1").first()).toBeVisible();
  let text = await page.evaluate(() => {
    const out: string[] = [];
    const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n = walk.nextNode(); n; n = walk.nextNode()) {
      if (!n.parentElement?.closest("script, style, noscript")) out.push(n.nodeValue ?? "");
    }
    return out.join(" ");
  });
  for (const ok of allowed) text = text.replace(ok, "");
  return falseClaims.filter((re) => re.test(text)).map(String);
}

async function expectNoFalseClaims(page: Page) {
  expect(await falseClaimsOn(page)).toEqual([]);
}

/** The banner must be the topmost element where its text sits, not hidden under the fixed header. */
async function expectBannerUncovered(page: Page) {
  const text = page.getByText(KY);
  await expect(text).toBeVisible();
  const box = await text.boundingBox();
  if (!box) throw new Error("banner has no box");
  const headerBox = await page.locator("header").first().boundingBox();
  // Above the header (landing, sticky nav in flow) or below it (fixed SiteNav), never overlapping.
  if (headerBox) expect(box.y >= headerBox.y + headerBox.height - 1 || box.y + box.height <= headerBox.y + 1).toBe(true);
  const onTop = await page.evaluate(
    ({ x, y, ky }) => document.elementFromPoint(x, y)?.closest("aside")?.textContent?.includes(ky) ?? false,
    { x: box.x + box.width / 2, y: box.y + box.height / 2, ky: KY },
  );
  expect(onTop).toBe(true);
}

for (const width of [1280, 375]) {
  test.describe(`marketing at ${width}`, () => {
    test.use({ viewport: { width, height: 800 } });

    for (const path of pages) {
      test(`${path} has no false claims or pay links`, async ({ page }) => {
        await page.goto(path);
        await expectNoFalseClaims(page);
        // Payments aren't live: no link offers to pay or start a trial.
        await expect(page.locator("body").getByRole("link", { name: /trial|buy|subscribe|upgrade|pay/i })).toHaveCount(0);
      });
    }

    test("the claim check sees a claim in its own list item", async ({ page }) => {
      await page.goto("/parents");
      // Right before a heading, so textContent would read "...7-day trialHeading" and \btrial\b would miss it.
      await expect(page.locator("main h2").first()).toBeAttached();
      await page.evaluate(() => {
        const ul = document.createElement("ul");
        ul.innerHTML = "<li>Ask about our 7-day trial</li>";
        document.querySelector("main h2")!.before(ul);
      });
      expect(await falseClaimsOn(page)).toContain(String(/\btrial\b/i));
    });

    for (const path of ["/", "/preview/home"]) {
      test(`${path} makes no SAT lesson claim`, async ({ page }) => {
        await page.goto(path);
        await expect(page.locator("h1").first()).toBeVisible();
        await expect(page.locator("body")).not.toContainText(/SAT Math mastery|Solving systems by elimination/);
        const sat = page.getByRole("group", { name: "Choose a test" }).getByRole("button", { name: "SAT" });
        if (await sat.count()) {
          await sat.click();
          await expect(page.locator("#preview-panel")).toContainText("SAT Reading and Writing");
          await expect(page.locator("#preview-panel")).not.toContainText(/lesson/i);
        }
        const learn = page.getByText(/^Short lessons/);
        if (await learn.count()) await expect(learn.first()).toContainText("SAT after launch");
      });
    }

    test("/sat makes no lesson claim", async ({ page }) => {
      await page.goto("/sat");
      await expect(page.locator("main")).toContainText("SAT lessons come after launch.");
      expect((await page.locator("main").innerText()).split("SAT lessons come after launch.").length - 1).toBe(1);
      await expect(page.locator("#sample")).toHaveCount(0);
      await expect(page.getByText(/sample lesson|Every lesson is built around one skill/i)).toHaveCount(0);
    });

    test("/pricing shows Free and Pro $25 and the Founding 100", async ({ page }) => {
      await page.goto("/pricing");
      await expect(page.getByRole("heading", { level: 2, name: "Free", exact: true })).toBeVisible();
      await expect(page.getByRole("heading", { level: 2, name: "Pro", exact: true })).toBeVisible();
      await expect(page.locator("main")).toContainText("$25 / month");
      await expect(page.getByText(/The first 100 people on the waitlist get Pro free, for good, while spots remain/)).toBeVisible();
    });

    test("/pricing has the price-lock line and no tutor wording", async ({ page }) => {
      await page.goto("/pricing");
      const main = page.locator("main");
      await expect(main).toContainText("Pro at $25 a month with your price locked in");
      await expect(main).toContainText("your price stays at $25 for as long as your subscription stays active");
      await expect(main).not.toContainText(/Ask Ace|AI tutor|tutor/i);
    });

    test("waitlist landing has an uncovered Kentucky banner and pricing", async ({ page }) => {
      await page.goto("/");
      await expectBannerUncovered(page);
      await expect(page.locator("#pricing")).toContainText("$25");
    });

    test("preview home has an uncovered Kentucky banner and no placeholder claims", async ({ page }) => {
      await page.goto("/preview/home");
      await expectBannerUncovered(page);
      await expect(page.locator("body")).not.toContainText(/early pilot|Placeholder quotes|Earn a freeze|AI tutor|Slope Shot|counts toward mastery/);
      await expect(page.locator("#pricing")).toContainText("$25");
    });
  });
}
