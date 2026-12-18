# Overnight report, Dec 18 2026

Six lanes ran from 00:50 to 06:00 ET against `course-ui`. Every merge had green CI and a review by a separate subagent. For small follow-up fixes after a review, I read the diff myself. Nothing touched `main`, production, Stripe live keys or real user data. No branch was force-pushed or deleted. Every lesson and video spec is still a draft.

`course-ui` now has **216 draft lessons**. 211 of them load into the app; the 5 ACT Science drafts stay unloaded. (Recounted after the run; the first count said 210 because BOTH Math is 73, not 67.)

| Section | Draft lessons |
|---|---|
| ACT English | 48 |
| ACT Math | 41 |
| ACT Reading | 19 |
| ACT Science | 5 (not loaded) |
| BOTH English | 21 |
| BOTH Math | 73 |
| BOTH Reading | 9 |

That includes the ACT strategy unit (U90) and Test Week (U99).

## Merged tonight

These are the PRs merged into `course-ui` from 00:50 to 06:00 ET, in merge order. The full per-merge log is in `docs/LAUNCH_PLAN.md` §10.

### Foundations, testing and ops
- #34 [F7] Postgres cutover runbook and rehearsal script.
- #54 [F7b] Runbook polish.
- #90 [F7c] Rehearsal script cleans up on signals and refuses a work folder another run is using.
- #38 [F6] Database indexes, unique diagnostic answers, and the IsStudent fix.
- #39 [F8] Scheduled jobs.
- #77 [F8b] Fixes for edge cases in the scheduled jobs.
- #42 Trailing-slash 301 redirect, and the Actillion invite redirects in one hop.
- #48 CI runs the marketing, attribution and home-hub Playwright specs.
- #43 ACT diagnostic e2e spec fixed (test-only).
- #92 [N2] Accessibility audit: axe passes 10/10 at desktop and 375px, and keyboard-only flows work.

### Test runner and Desmos
- #29 [T1] Full-length and single-section ACT runner.
- #69 [T5] ACT score report: scores, timing, skills missed and a full review.
- #32 [T3] Shared Desmos calculator in a same-origin frame.
- #74 Desmos follow-ups: graph-only rows, panel clamp, save on unload, math flag.
- #83 [T3c] Graph size cap raised.
- #88 [T3d] Graph size counted the way the browser counts it, and the amber bar shows when a save is refused.
- #73 Desmos lesson block: an inline calculator, graph checks and a typed fallback. Practice only, not scored.

### Accounts, privacy and growth
- #28 [A2] Age gate, terms acceptance and the privacy draft.
- #66 [A2b] Account hardening.
- #89 [A2c] Privacy text: a referral code is saved with the waitlist signup or the account.
- #31 [A5] Founding 100, waitlist matching and the confirmation email.

### Public pages and app home
- #26 [P1b] Remaining false claims removed site-wide.
- #46 [P1c] Tutor lines removed from the privacy policy.
- #78 [P1d] Ask Ace hidden for launch: every tutor route returns 404 when `FEATURE_TUTOR` is off, and the default build has no tutor chunk.
- #100 Reaching the daily goal is recorded live, once per day.

### Games
- #37 [C5] Games wired to the knowledge model.
- #61 Game choices are decided on the server.
- #91 [C5b] Boss Level follow-ups.
- #94 Boss Level link on course-map unit pages.
- #97 Launch games listed first (A or B, Beat Ace, Kart Race) with the daily pick unchanged, plus e2e tests.

### Knowledge model
- #18 [KM-core] Skill events, BKT and prerequisites.
- #30 [KM-predict] Behaviour signals and the score predictor.
- #35 [KM-db] Course map read from the database.
- #44 [KM-rec] Recommender: next-up pick, `game_played` and `daily_goal_hit`.
- #51 [KM-rec2] Ranking, state ladder and strategy units, per LAUNCH_PLAN §4.
- #47 [KM-plan] Daily plan v1, behind the `plan_v1` flag.
- #56 [KM-feedback] Weekly item stats, question and lesson flags, and the ops view.
- #57 [KM-backfill] Knowledge rebuilt from answers and game events.
- #60 [KM-progress] Progress page with the Aptora predicted score and test habits.
- #85 Property and edge tests for the knowledge model.
- #98 Provider fallback tests fixed after the per-request snapshot change.
- #76 182 edge tests for K0, KM-core and A1.

### Content pipeline
- #49 Lesson and deck draft gate, and course-map length slugs.
- #58 Course-map draft loader: drafts pass the graders' checks before loading.
- #79 College Board and stock official stems replaced, and the originality scan widened.
- #101 Validator warns when a trap code doesn't fit the lesson's test and section.
- #102 33 out-of-section trap codes fixed, and general math codes now apply to both tests.
- #104 ACT-MATH-U05-S05 retag.

### Lessons and video specs
- #25 Priority 1 video specs.
- #33 Strategy units, Test Week and the Desmos Playbook.
- #40, #53, #64 ACT English lessons.
- #68, #75 ACT Reading lessons.
- #65, #81 ACT Math lessons.
- #63, #72 BOTH English lessons.
- #52, #82, #84 BOTH Math lessons.

### Docs
- #36 Overnight log.

### Merged after 05:30
- #87 6 BOTH Math middle lessons; every key solved twice; every trap code is a math code.
- #105 ACT-MATH-U04-S02: the Science code `wrong_axis` replaced by a new math code.
- #41 [S1] Onboarding test-date presets with the Kentucky state ACT: March 2027, exact date TBC, no day countdown. Profile saves keep the preset, and an exam change rechecks the date. Three review rounds.

**Total: 66 PRs merged into `course-ui` during the run.**

## In progress per lane

| Lane | Done in queue | Open now | Exact next step |
|---|---|---|---|
| 1 | 100% of the queue (N1, F4, F6, F7, F8, CI) | #99 [N3] perf budget (#87 and #105 merged after 05:30); #59 and #71 (workflow, Rahbe) | #99 conflicts with the Ask Ace change in 4 import lines, and its PERFORMANCE.md numbers are stale (the lesson route saves 6.8 KB, not 8). Merge course-ui, keep `FEATURE_TUTOR` and the `practiceHooks` import, re-run `bundle_budget.mjs`, paste the numbers, then review. |
| 2 | about 85% (K0, T1, T3, T5 and the Desmos block done; T2 and T8 open) | #62 [T2] test tools; #70 [T8] 1366x768; #103 Desmos check fixes; #106 too-large bar | #41 is merged, so re-run #62's CI. It's red only because its migration 0022 needs #41's 0021. Then review #62. For #70: after #62, rebase so the diff is just the 4 e2e files, and make the two `if (count)` checks into real assertions. Review #103 and #106. |
| 3 | about 75% (A1, A2, A5 done; linking, B1, B2 in review) | #45 linking, #50 B1, #55 B2; #80 A3 round 4 | **First: check #80's CI.** Lane 3's local run hit errors it couldn't pin down. If `ops.tests.DataTests.test_analytics_and_search` fails, suspect the analytics `days` change. #80 must also drop #76's N1 `expectedFailure` in the same push. Then run review round 5 on #45, #50 and #55; all three are green. |
| 4 | 100% (P1, S1, S2, C5, Boss) | #93 [P2] Kentucky page (draft, post-launch item) | #41 is merged. Next: #93 (P2 Kentucky page) stays a draft until Rahbe gives the exact date. Then whichever of #41 and #80 is second switches `current_score` to the ASCII-only number field. #80 is second, so #80 does it. |
| 5 | about 70% (manifest, P1 specs, strategy, Playbook, Test Week and the ACT E/M/R lessons done; P2 specs part-way; ACT Science and SAT lessons not started) | #86 P2 English specs (143); #96 P2 Reading specs (82); #107 P2 Math specs part 1 (139 of 306) | Review #86, #96 and #107; CI on all three was re-running after a course-ui merge. Then write the remaining 167 P2 Math specs: BOTH-MATH U08–U11 and ACT-MATH U00–U06. |
| 6 | 100% (KM-core through backfill, tests, trap validator) | #95 (workflow, Rahbe) | When #87 is clean on course-ui, switch #101's trap rule from a warning to an error (one line in `validate_drafts.py`). |

#87 and #105 merged at 05:46, so course-ui has no trap codes outside their section. Switching #101's rule to an error is a one-line follow-up.

## Overnight decisions

All of these are logged in `docs/LAUNCH_PLAN.md` §10.

### Content
- Lessons describe the SAT question in our own words. College Board and stock official stems are replaced everywhere and banned by the originality scan.
- There is one exact made-up-study note. It's required for invented data framed as a real study or person, including people quoted in news-style passages.
- Trap codes must fit the lesson's test and section. Codes for error types shared across sections list both sections' skills.
- General math codes apply to both tests: `arithmetic_error`, `off_by_one`, `order_matters` and `with_replacement`.
- The validator only warns for now. It becomes an error once the open lesson PRs are clean.
- While a big lesson PR is resolving a `traps.csv` conflict, no other PR that touches `traps.csv` merges.
- Spot-the-mistake explanations number steps from 1.

### Desmos
- Desmos lesson steps are practice-only and not scored on the server for launch.
- The graph save cap is 3 × 200k characters plus 4 KB.

### Tutor and score report
- The tutor API is gated on the server with `FEATURE_TUTOR` and returns 404 when off. Ask Ace is hidden for launch.
- The ACT score report shows the full key and explanations.

### Games
- The launch racing game is Kart Race.
- The catalog lists A or B, Beat Ace and Kart Race first, and the daily pick order is unchanged.
- Boss Level opens a U04 review.

### Parent linking and billing
- Parent-link guess caps are 10 a day per student and 200 a day per IP, with atomic counters.
- Refunds for canceled duplicate or orphaned subscriptions stay manual.
- Stripe events without our environment marker are ignored.
- Stripe events for an inactive user are audited once per subscription and status, and never auto-canceled.

### Security and onboarding
- `SECURE_SSL_REDIRECT` fails closed: only 0, false, no or off turn it off, and an unknown value turns it on with a warning.
- A profile save that sends back the saved test date unchanged keeps the saved preset and skips the calendar check. An exam change still rechecks the date.
- The brand-blue contrast item is left for Rahbe. The accessibility spec reports it without failing.

### Review process
- #41's round-2 fixes got a fresh reviewer pass instead of my own diff check, because they touched the server, the profile form and the backfill.

## Waiting for Rahbe

- Exact date of Kentucky's March 2027 state ACT (onboarding shows "exact date TBC" until then).
- Whether Kentucky's March 2027 state ACT includes Science (decides ACT Science lesson priority).
- Delete the `prototype` branch (tag `archive/prototype` already points at it).
- Cutover on Dec 28 per the cutover runbook (`docs/cutover-runbook.md`, merged in #34): production branch, Railway dashboard settings before Jan 1, `SITE_URL`, `NUM_PROXIES`, daily backups. Approved 2026-12-18; Rahbe runs it.
- Publishing: every lesson and video spec stays a draft until Rahbe publishes.
- Merging `course-ui` into `main`.
- Merge #59 (Actillion Playwright CI job; reviewed and green). GitHub refused the merge from here because the CLI token lacks the `workflow` scope. Either merge it in the GitHub UI, or run `gh auth refresh -s workflow` yourself.
- Stripe test-mode account and keys (`STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`), the customer portal, and billing terms for `legal.ts` before live keys.
- Run `knowledge_backfill` on production after the knowledge model ships (it rebuilds every student's skill estimates).
- Before deploying F6: confirm no production user lacks a profile (`User.objects.filter(profile__isnull=True, admin_account__isnull=True).count()` should be 0).
- Merge #67 (draft validators and the --deep originality scan in CI; workflow file, so it needs your token or the GitHub UI). Merge it after #33.
- Confirm: a parent can pay for a student through the student's pay link without being linked first (B2, #55). Unlinking doesn't stop the subscription; the parent cancels it in the portal.
- `/terms` still mentions "Premium and Family plans" (marked draft pending legal review); it needs your legal wording for Free and Pro.
- Merge #71 (Playwright step runs even when smoke fails; fail on flaky tests on push). Workflow file.
- Set `VITE_DESMOS_API_KEY` as a Railway **build** variable (the Dockerfile already accepts it as a build arg). Without it the calculator button stays hidden in production.
- Billing: when Aptora cancels a duplicate, an orphaned (student deleted) or a closed-account (under 13) subscription, any charge already taken is not refunded automatically. The ops audit (`billing.duplicate_canceled`, `billing.orphan_canceled`, `billing.closed_account_canceled`, each with `needs_refund`) flags each one for a manual refund in the Stripe dashboard. For a duplicate, refund its charge. Otherwise refund what was paid for the current billing period (the latest invoice). The emails and Terms §7 promise exactly that. Closing an under-13 account flags every subscription on it, including months-old and self-paid ones. A parent who paid is emailed. A self-paid one gets no email (the closed child's address isn't contacted), and its audit row says to refund the paying card without notice. Whether to narrow that to a just-paid payment only is your call.
- Whether to delete deactivated under-13 accounts outright.
- Whether to email Founding 100 people already on the waitlist.

- After the next production deploy, check for console-edited questions that still use a College Board stem (`Question.all_objects.filter(prompt__icontains="most logical transition")` and the Standard English conventions stem) and fix them in the console; `load_content` skips console-edited rows.

- Brand blue #3478F6 as small text on white is 4.07:1 (below WCAG AA 4.5:1), on the 01–04 step numbers in /preview/home. Keep, darken for text only, or enlarge.
- Merge the workflow-only CI PR that wires the accessibility spec and draft validators (after #92). It should also add `onboarding-preset` to the Marketing, attribution and home hub Playwright step (after #41).
- Merge #95 (CI wiring for the a11y spec, draft validators and `onboarding-preset`). It's a workflow file, so it needs your token or the GitHub UI.
- The ACT Science drafts (5) stay unloaded until you confirm Kentucky's test includes Science.

## At risk for Jan 15, with proposed cuts

1. **Billing (B1, B2, linking: #45, #50, #55).** Four review rounds so far, no Stripe test keys yet, and Lane 2's paywall gating can't start until #50 merges.
   - **Proposed cut:** launch with everyone on Free plus the Founding 100 on Pro, and turn on checkout once B1 and B2 pass review and you've added test keys. The price-lock copy stays, since it promises nothing that doesn't exist.
2. **Review throughput.** 18 PRs are open (4 are workflow PRs for you, 1 is this docs PR) and reviews are the bottleneck: they took up to 4 rounds on the billing and onboarding PRs.
   - **Proposed cut:** these PRs aren't needed for Jan 15: T8 (#70), T3 polish (#103, #106), N3 (#99) and P2 Kentucky (#93). That leaves reviewer time for S1, A3, T2 and billing.
3. **Kentucky Science and the exact date.** Unknown. If Science is included, ACT Science lessons and videos are needed and haven't started; the 5 Science drafts are unloaded.
   - **Proposed cut:** launch Science as a "coming soon" section. Don't promise it in copy.
4. **Priority 2 video specs (167 left) and SAT-only lessons.** Specs aren't videos; Lane 5 never makes videos.
   - **Proposed cut:** priority 2 specs and SAT-only lessons are not launch blockers. The launch content is ACT E/M/R plus BOTH, and that is drafted.
5. **Publishing.** All 216 lessons are drafts. Every one needs your publish step, and that takes time.
   - **Proposed cut:** publish by unit, in the recommender's order: strategy and Test Week first, then the top-ranked skills. Units without a full set stay hidden.
6. **Workflow-scope CI PRs (#59, #67, #71, #95).** Until you merge them, CI doesn't run the a11y spec, the draft validators as their own job, the Actillion spec, or the onboarding-preset e2e.
   - The draft validators already run inside the Django suite (#64), so the main gap is the e2e coverage.
