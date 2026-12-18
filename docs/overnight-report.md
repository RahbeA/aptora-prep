# Overnight report, Dec 18 2026

Running all six lanes from 00:50 to 06:00 ET. This file is updated through the night; the final version is written at 06:00.

## Merged tonight

(One line per PR.)

## In progress per lane

(Filled in at 06:00.)

## Overnight decisions

- 00:55 · `node_modules` in worktrees of merged work (A1, S2, N1) replaced with symlinks to the shared `aptora-f1` copy to keep disk above 4 GB; lockfiles were identical.

- 01:02 · Existing accounts that answer under 13 are deactivated and logged out, not left active.
- 01:02 · Lesson loader gets a draft gate before reading `course_drafts/`; ACT Science drafts stay unloaded.
- 01:04 · Founding 100 is frozen at 100 grants; late-imported earlier rows get none.
- 01:04 · Waitlist confirmation email ships without double opt-in (no marketing content, throttle kept).
- 01:10 · Synced `knowledge/fixtures/interactives.csv` on #25 myself; course-map edits must sync fixtures in the same commit.

## Waiting for Rahbe

- Exact date of Kentucky's March 2027 state ACT (onboarding shows "exact date TBC" until then).
- Whether Kentucky's March 2027 state ACT includes Science (decides ACT Science lesson priority).
- Delete the `prototype` branch (tag `archive/prototype` already points at it).
- Cutover on Dec 28 per the cutover runbook (in open PR #34): production branch, Railway dashboard settings before Jan 1, `SITE_URL`, `NUM_PROXIES`, daily backups. Approved 2026-12-18; Rahbe runs it.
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
- Billing: when Aptora cancels a duplicate or orphaned subscription, any charge already taken is not refunded automatically. The ops audit (`billing.duplicate_canceled`, `billing.orphan_canceled`) flags each one for a manual refund in the Stripe dashboard.
- Whether to delete deactivated under-13 accounts outright.
- Whether to email Founding 100 people already on the waitlist.

- After the next production deploy, check for console-edited questions that still use a College Board stem (`Question.all_objects.filter(prompt__icontains="most logical transition")` and the Standard English conventions stem) and fix them in the console; `load_content` skips console-edited rows.

- Brand blue #3478F6 as small text on white is 4.07:1 (below WCAG AA 4.5:1), on the 01–04 step numbers in /preview/home. Keep, darken for text only, or enlarge.
- Merge the workflow-only CI PR that wires the accessibility spec and draft validators (after #92). It should also add `onboarding-preset` to the Marketing, attribution and home hub Playwright step (after #41).

## At risk for Jan 15

(Filled in at 06:00.)
