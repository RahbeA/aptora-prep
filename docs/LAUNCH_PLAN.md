# Aptora launch plan: orchestrator instructions

You are the lead engineer and orchestrator for Aptora's launch. Aptora is an ACT-first test prep platform (github.com/RahbeA/aptora-prep). **Launch is January 15, 2027. The date does not move.** Today is December 18, 2026.

Your job is to coordinate the work, not to write most of the code yourself. Run subagents in parallel, one per lane, each in its own git worktree. Review and integrate their work, and keep me (Rahbe) informed. Re-read this file whenever you start a new phase or lose track. It is the source of truth, along with `docs/CONTENT_PLAN.md` (what the course must cover and the video format) and `docs/BUILD_STATUS.md` (your earlier audit).

---

## 1. Ground rules

### What you may do without asking
- Create worktrees and branches, spawn subagents, write code, write tests, open PRs.
- Merge a PR into the integration branch `course-ui` once CI is green **and** a separate review subagent has passed it (section 5).
- Run anything against local or staging databases.
- Edit `docs/BUILD_STATUS.md` and this file's progress log (section 10).

### What needs my explicit yes first
- Anything touching **production**: deploys, the production Postgres cutover, production data, production env vars.
- Merging `course-ui` into `main`.
- Stripe **live** keys, or anything that charges real money.
- Publishing content. Lessons stay as drafts until I publish them.
- Deleting branches, force-pushing a shared branch, or rewriting history on `main` or `course-ui`.
- Adding a paid third-party service.

### Never
- Print, log or commit secrets. Add `.dev-test-accounts.txt` to `.gitignore` in the first PR.
- Run destructive database commands outside a throwaway local or test database.
- Use official ACT or College Board questions. Every question is written in-house.
- Redraw or restyle Ace. Use the existing Ace assets and rig output only. Brand colors: blue `#3478F6`, navy `#101C38`.
- Write copy that promises features that don't exist, or invents scores or testimonials.

---

## 2. Decisions already made (don't re-ask)

1. **Auth:** keep Django sessions. Firebase stays for the Google popup only. No email-link sign-in at launch.
2. **Base branch:** `course-ui` is the base. After F1 merges, tag `prototype` as `archive/prototype`. I'll approve deleting branches later.
3. **Homepage:** `main`'s waitlist landing stays at `/` until launch day. The app lives at `/app`.
4. **Pricing at launch:** Free + Pro $25/mo with the price locked while subscribed. Founding 100 (first 100 waitlist signups by `created_at`) get permanent Pro. No Family plan, no trial, no test-date pass at launch.
5. **Science and Writing:** out of launch scope unless I say Kentucky's March 2027 state ACT includes Science.
6. **Launch games:** A or B (reworked into the grammar format: two sentences, pick the correct one), Beat Ace (math traps), and the racing game. All three report per-skill results.
7. **Parent linking:** keep email invites and add a 6-character code plus a tokenized invite link. No parent QR.
8. **Under 13:** blocked at signup. Store birth month and year and terms acceptance. Update the privacy draft so it doesn't promise parental consent.
9. **Desmos:** I have a production API key. It lives only in the environment variable `VITE_DESMOS_API_KEY` (Railway and my local `.env`). Never write it in code, docs, tests or commits. Build one shared Desmos component that loads the Desmos API script with that key, and use it everywhere: the test runner, lesson blocks and the Desmos Playbook.
10. **Analytics:** our own `Event` table and endpoint, viewed in the ops console. No third-party trackers.
11. **Aptora score:** shown on each exam's own scale (ACT 1-36), labeled "Aptora score" with a note that it isn't an official score.
12. **AI tutor:** post-launch. Authored hints come first.
13. **Designs:** I'll export the Claude Design files into `/design`. Until then, follow the existing UI.
14. **Hosting:** Railway Postgres with daily backups.

**Post-launch (don't build now):** teacher role and dashboards (A3/A4, though `?ref` codes are captured in A1), paper mode (T6), Science and Writing (T7), 2x time beyond the existing 1.5x (T4), the CMS approval workflow (C2), trap tagging of all 2,620 form items (C3), flag queue (C4), hint ladder and AI tutor (C8), Mux upload tooling and videos (C9), coin shop and streak freezes (S3), test-date pass (B3), extra emails (B4), Kentucky and teacher landing pages (P2), public Actillion leaderboard (P3), accessibility audit, performance budget and remaining fixes (N2-N4).

---

## 3. Phases and schedule

| Dates | Phase | Done when |
|---|---|---|
| Dec 18-20 | **Phase 0.** You do F1 yourself (no subagent; it touches everything). In parallel: a subagent for F3 (CI), and Lane 5 starts the course map from the official specs (CONTENT_PLAN section 1). Then F2. | `course-ui` contains `main`; CI runs on every PR; all tests green |
| Dec 21-31 | **Phase 1.** Start Lanes 1, 2, 3, 4, 6. Lane 5 finishes the course map (Dec 22), video manifest (Dec 23) and priority 1 video specs (Dec 26), then drafts lessons. Lane 2 does K0 (Dec 22-27). | F4-F8, A1, A2, A5, K0 merged. Course map approved by me. Production cutover runbook ready for me by Dec 27. |
| Dec 28 | **I run the production Postgres cutover** using Lane 1's runbook. Nothing else merges that day. | Production reads from Postgres |
| Jan 1-7 | Lanes continue. | T1, T2, T5, B1 (Stripe test mode) merged |
| Jan 8-12 | Lanes finish. | B2, P1, S1, S2, C5, knowledge model v1 with the recommender, N1 events, every ACT English, Math and Reading lesson and all ACT strategy units drafted, priority 2 video specs, T3 if key exists |
| Jan 13-14 | **Code freeze.** Only launch-blocking fixes. Run section 8. | Section 8 checklist all green |
| Jan 15 | I merge `course-ui` into `main` and deploy. | Live |

If any lane is going to miss its date, tell me the same day and propose what to cut. Never absorb a delay silently.

---

## 4. Lanes

Every lane is one subagent with its own worktree (`git worktree add ../aptora-lane-N -b lane/N-<task> course-ui`). Each lane **owns** the files listed. Only the owner edits them. If a lane needs a change in someone else's files, it writes a line under **Cross-lane requests** in `docs/BUILD_STATUS.md`, and you route it to the owner.

Migrations: only the owning lane creates migrations for an app. New apps get new owners so lanes don't collide.

### Lane 1: Platform
**Owns:** `backend/config/*`, permission base classes, `Dockerfile`, `railway.json`, `deploy/`, `scripts/`, ops management commands, `.github/`, the new `analytics` app.

| ID | Task | Acceptance test |
|---|---|---|
| F4 | `DEFAULT_PERMISSION_CLASSES=IsAuthenticated`, default throttles, `NUM_PROXIES=1` for Railway, shared cache (database cache is fine), HSTS + SSL redirect + basic CSP when not DEBUG (the CSP must allow everything the Desmos API loads from `https://www.desmos.com`; check by loading the calculator under the production CSP), safe `X-Forwarded-For` handling in `ops/audit.py`, gate `/dev/*` routes to DEBUG builds | A view with no `permission_classes` returns 403 anonymously; two clients behind one proxy get separate throttle buckets; a non-DEBUG response has HSTS; `/dev/game-kit` 404s in a production build |
| F5 | Server-side email verification on student, parent and family-accept endpoints | An unverified student gets 403 from `/api/learning/summary/` and from accepting a parent invite; both work after verifying |
| F6 | Composite indexes (`Answer`, `GameRound`, `PracticeSession`, `Attempt`, `ParentLink.email`), lower(email) functional indexes, unique (user, attempt, question) on diagnostic answers, fix `IsStudent` admitting profile-less users. **Coordinate:** learning migrations belong to Lane 2, so send Lane 2 the model changes as a cross-lane request, or do F6 before Lane 2 starts T1 | Concurrent saves of one answer leave one row; a profile-less admin gets 403 on learning endpoints |
| N1-core | `analytics` app: `Event(user, role, name, props JSON, signup_source, created_at)`, a `track()` helper for server code, a `POST /api/events/` endpoint for client events (allowlisted names, throttled), and an ops console view. **Ship by Dec 24** so other lanes can call `track()` | Calling `track("test_complete", user, {...})` writes a row; unknown event names are rejected |
| F7 | Postgres: rehearse the full cutover on staging (`pg_preflight` → load → `pg_verify_cutover`), fix Actillion's answer counter race with `select_for_update`, set up daily backups, do a restore drill, and write `docs/cutover-runbook.md` with exact commands for me. **Runbook ready by Dec 27** | Staging runs on Postgres with matching row counts; a restored backup boots |
| F8 | Railway cron for `send_digests`, `actillion_nightly`, `actillion_generate` | On staging, a digest run sends once (no duplicate on rerun) and Actillion keeps 21 days scheduled |

### Lane 2: Test runner
**Owns:** `backend/learning/models.py` and all `learning` migrations, `learning/views.py`, `learning/urls.py`, new `learning/act_runner.py`, ACT-DX1 code, runner and results pages and components.

| ID | Task | Acceptance test |
|---|---|---|
| T1 | Full-length and per-section runner on the 20 ACT forms: start, serve, server clock per section, autosave every answer, resume with time intact, raw → scale via `ScoreTable`, composite = round(avg(E, M, R)). Use the existing `AttemptSection` and `FULL_LENGTH` kind. Replace "Coming soon" on Assessments | A student completes form A01 end to end; killing the tab mid-section and reopening resumes at the same question with the same time left; the composite matches a hand calculation |
| T2 | Tools shared with ACT-DX1: timer hide, mark for review, navigator, answer eliminator, passage highlighter. 1.5x time from the profile also applies here | Every tool works with mouse and keyboard; highlights persist on resume |
| T5 | Score report: composite, section scores, per-question time (`time_ms` is already stored), skills missed, full review with explanations | The report for a finished A01 attempt shows all of the above |
| T3 | **Desmos, done early (start right after T1's skeleton).** One shared `DesmosCalculator` component that loads the Desmos API with `VITE_DESMOS_API_KEY`, with two modes: **test mode** (configured like the official testing build: notes, folders and images off; draggable and resizable in the runner; graphing and scientific toggle) and **lesson mode** (preset expressions and viewport from lesson data). In the runner: graph state saved with each answer. Plus a **Desmos lesson block**: calculator with preset state, guided steps, and a check that reads the calculator's state (for example an expression or an intersection point) to grade the student. A clear error message if the script fails to load | A graph made on Q12 reappears on Q12 after navigating away and back; a lesson block that asks for the intersection of two lines grades a correct graph as right; the key appears nowhere in the repo (`git grep` finds nothing) |
| T8 | Playwright project at 1366x768 (Chromebook) for the runner and ACT-DX1 | The suite passes at 1366x768 with no horizontal scroll |
| K0 | **Content contract in the database (start Dec 22, finish by Dec 27, before T1 gets far).** Add to `learning` models: `Skill.code` (the course-map skill ID, unique) and `Skill.test`; `Question.secondary_skills` (M2M), `desmos_able`, `est_seconds`, `test_format`, and trap codes per distractor; `skill_ids` and `behaviors` on lessons and strategy units; skill prerequisites with a `hard`/`soft` strength; and a `Video` model (`video_id`, `title`, `type`, `skill_ids`, `status`, `mux_playback_id`). Write `import_course_map` (upserts skills, units and prerequisites from `content/course-map/`), `apply_skill_crosswalk` (retags existing questions and answers from old skills to new IDs, with a dry-run mode), and `import_video_manifest` (syncs `content/videos/manifest.csv`). Lesson video blocks reference a `video_id` and resolve the Mux ID from the `Video` table | After running all three commands on a copy of the database: every question has a course-map skill, no existing answer loses its skill, running them twice changes nothing, and a lesson's video slot plays once its manifest row has a Mux ID |
| Events | `track()`: `diagnostic_complete`, `test_complete`, `lesson_complete` | Rows appear when each happens |

### Lane 3: Signup and money
**Owns:** `backend/accounts/*`, `backend/waitlist/*`, the new `billing` app, auth pages, account settings pages, parent settings page.

| ID | Task | Acceptance test |
|---|---|---|
| A1 | First-touch attribution: on first visit, store `utm_source/medium/campaign/content/term`, `ref`, `series`, `ep` and the landing path in a first-party cookie (30 days). Send it with waitlist signup and account signup. Store on the waitlist row and on a `SignupSource` record linked to the user | Landing on `/?utm_source=tiktok&series=beat-ace&ep=4`, browsing two pages, then signing up stores all of it |
| A2 | Birth month and year at signup; under 13 is blocked with a friendly message; store terms acceptance with a timestamp; update the privacy draft wording | A 12-year-old can't create an account; a 16-year-old can, with terms acceptance stored |
| A5 | On account signup, match the waitlist by email (case-insensitive); the first 100 waitlist rows by `created_at` get a frozen `founding_100` flag that grants permanent Pro; send a waitlist confirmation email on waitlist signup | Signing up with waitlist row #37's email grants Pro with no payment; row #101 doesn't |
| Linking | Add a 6-character parent code and tokenized invite link next to the existing email invite; add the delete-account control to parent settings | A student enters a parent's code and the link becomes active after the student accepts |
| B1 | Stripe in **test mode**: products for Free and Pro $25/mo, Checkout, customer portal, webhooks → `Subscription`/`Entitlement` in Django, server-side gating of Pro features (all 20 full tests beyond the first, locked course units). Founding 100 entitlement bypasses Stripe | A test card upgrades a student, Pro features unlock immediately, cancelling in the portal removes Pro at period end, and the webhook is idempotent |
| B2 | Ask a parent to pay: the student creates a link with a note; the parent opens it, signs in or creates an account, pays through Checkout, and Pro applies to that student | The full flow works end to end in test mode |
| Events | `waitlist_join`, `signup_complete`, `paywall_view`, `checkout_complete` (server-side from the webhook) | Rows appear |

### Lane 4: Front of house
**Owns:** `frontend/src/pages/Home.tsx`, `components/home/*`, `components/waitlist/*`, `pages/Pricing.tsx`, `pages/app/Onboarding.tsx`, `pages/app/Dashboard.tsx`, `frontend/src/games/*`, prerender config.

| ID | Task | Acceptance test |
|---|---|---|
| P1 | Landing and pricing: real pricing (Free + Pro $25), Kentucky banner ("Every Kentucky public junior takes the ACT in March 2027"), remove false claims (streak freezes, 7-day trial, badges if not real, placeholder testimonials). Per-page meta tags on every prerendered page (the `course-ui` prerender only swaps the title) | No claim on the site points to a feature that doesn't exist; each page has its own canonical and description |
| S1 | Onboarding test-date presets: "Kentucky state ACT, March 2027", national ACT dates, "Not booked yet". Add optional current score and school | A new student can pick the Kentucky preset |
| S2 | Home hub: daily goal ring, Actillion link | Visible on the dashboard |
| C5 (frontend) | **All 13 games** report per-skill results to Lane 6's endpoint, using the skills mapped in `content/course-map/interactives.csv`. Games that generate items in the browser tag each generated item with its course-map skill. Rework A or B into the grammar format. Do A or B, Beat Ace and the racing game first (required for launch), then the rest. A game that isn't wired by Jan 12 stays in the Games tab but is left out of lessons and the recommender until it is. Add a Boss Level unit review that pulls questions from the unit's skills | Every game in a lesson creates skill events when played; a unit's Boss Level only uses that unit's skills |
| Events | `landing_view`, `onboarding_step` (client, via `/api/events/`) | Rows appear |

### Lane 5: Course content
**Owns:** `docs/CONTENT_PLAN.md`, everything under `content/` (course map, sources, traps, prerequisites, crosswalk, video manifest and specs), and lesson and content data under `backend/learning/content/`. No model or migration changes; send those to Lane 2.

**`docs/CONTENT_PLAN.md` is Lane 5's full instructions. Follow it exactly, including its deadlines in section 6.** In short:
1. A complete course map for **both** the ACT and SAT, built from the official specifications and checked by an independent second pass, so nothing that can be on either test is missed. Shared skills are tagged `BOTH` and written once.
2. Strategy units for each test and each section, plus the Desmos Playbooks and Test Week.
3. One lesson per skill, from the fixed template. ACT English, Math and Reading are drafted before launch; ACT Science and all SAT lessons after.
4. The full video manifest and one spec per video, in the fixed format. **I make the videos myself with Claude. No lane generates, renders or uploads videos.** When I upload one, I fill in its Mux ID in the manifest and `import_video_manifest` picks it up.
5. The content-to-model tags in CONTENT_PLAN section 8 on every question, lesson and video.

Every answer key is solved twice by two different subagents. All lessons stay as drafts until I publish them. Batch 3 to 4 lessons per PR. Spread lesson drafting across several subagents (for example one per section), each owning its own section's files.

### Lane 6: Knowledge model (built on the content)
**Owns:** a new Django app `knowledge` (its own models and migrations), `pages/app/Progress.tsx`, the "next up" recommendation component, and the plan logic behind a feature flag. Reads `learning` content and answers; never modifies `learning` models (send those to Lane 2).

**The model and the content are one system.** The model tracks exactly the skills in the course map, reads every question's tags and the prerequisite graph (CONTENT_PLAN section 8), and recommends specific lessons, videos, strategy units and practice from that same map. Until Lane 2's K0 lands, build against fixtures that follow the contract, then switch to the real tables.

| Task | Spec | Acceptance test |
|---|---|---|
| SkillEvent | `SkillEvent(user, skill, correct, source, seconds, created_at)` plus `POST /api/knowledge/events/` for games (validated, throttled, capped per round) | A game round writes events for its mapped course-map skills |
| BKT | `SkillKnowledge(user, skill, p_known, n_obs, updated_at)` for every course-map skill, with per-skill parameters (`p_init`, `p_learn`, `p_slip`, `p_guess`), defaults 0.3, 0.15, 0.1, and guess = 1 / number of choices (0.05 for typed answers). Each answer updates its primary skill fully and each secondary skill at half weight. Difficulty adjusts slip and guess (harder items: more slip, less guess). Seed `p_init` from ACT-DX1. `BOTH` skills are one knowledge state shared by ACT and SAT. Knowledge can go down. Map `p_known` to the existing 0-3 display levels | Unit tests match hand-computed BKT updates; three wrong answers in a row lower `p_known`; an answer on a `BOTH` skill moves the student's ACT and SAT view together |
| Prerequisite awareness | If a skill is weak and one of its `hard` prerequisites is also weak, the prerequisite is recommended first. A skill can't show as mastered while a `hard` prerequisite is below 0.4 | A student weak on both factoring and quadratics is sent to factoring first |
| Behavior signals | From timing and answers on the runner, diagnostics and timed practice: compare actual time to `est_seconds` per section, and track blanks, repeated trap codes and Desmos use on `desmos_able` items. Derive the behavior flags from CONTENT_PLAN section 8 (`pacing_too_slow`, `trap_prone`, `desmos_underused`, and so on) | A student who averages 1.5x `est_seconds` on ACT Math gets `pacing_too_slow` for that section |
| Score predictor | For a reference form: P(correct) for each question = p_known × (1 − slip) + (1 − p_known) × guess, using the question's skills and difficulty. Expected raw per section = the sum, converted with `ScoreTable`. Range from the variance of the sum. Composite = rounded average of E, M, R. For each section, also list the 3 skills that would add the most predicted points if mastered. Shown on Progress as "Aptora predicted score" with its range | p_known = 1 everywhere predicts near 36; 0 everywhere predicts near chance; the "most points" skills are the frequent, weak ones |
| Recommender | A single "next up" function used by the dashboard, the plan and lesson end screens. It ranks skills by predicted points gained × (1 − p_known), adjusted for prerequisites, then picks the right content for that skill from the map: the lesson if not started, its `EXP` video or a simulator mapped to the skill if the lesson was done but checks are failing, `WALK` videos, practice or a game mapped to the skill once p_known is between 0.4 and 0.8 (rotate between them so practice doesn't get stale), and a timed set once above 0.8. Behavior flags insert the matching strategy unit or `DESMOS` video. Only content whose status is published shows up | A seeded student gets a lesson first; after failing its checks they get the explainer video; with `pacing_too_slow` they get the section's strategy unit |
| Plan v1 | Fill `daily_minutes` from the recommender, using `est_seconds` and video `target_minutes` for time, plus due `ReviewItem`s. Behind feature flag `plan_v1` | A student with 20 daily minutes gets about 20 minutes of items |
| Content feedback | A weekly job that writes `content/reports/item-stats.csv` and an ops console view, and flags questions and lessons per CONTENT_PLAN section 8 | Seeded data with a mis-keyed question gets that question flagged |
| Backfill | A management command that rebuilds all knowledge state from existing Answers and SkillEvents (after Lane 2's crosswalk has run) | Running it twice gives the same result |
| Events | `game_played`, `daily_goal_hit` | Rows appear |

**Not now:** fitting parameters per skill with pyBKT once there's enough data; calibrating the predictor against official scores (students' spring 2027 Kentucky ACT results are the first real labels); half-life regression for review timing; IRT item calibration. Write `docs/knowledge-model.md` explaining v1, the content contract and these next steps.

---

## 5. How you run subagents

**Brief every subagent with:** its lane, the task ID, the files it owns, the acceptance test, and sections 1 and 2 of this file. It doesn't need the whole plan.

**For every task, the subagent:**
1. Works only in its worktree, on branch `lane/<N>-<taskID>`.
2. Writes tests first where possible, then the code.
3. Before opening a PR: rebases on the latest `course-ui`, then runs the backend tests (on Postgres), `tsc --noEmit`, `vite build`, and the relevant Playwright specs.
4. Opens one PR per task, titled `[<taskID>] <short description>`, with the acceptance test and how it was verified in the description.

**Before you merge any PR:** spawn a separate **review subagent** that did not write the code. Give it the PR diff, the task's acceptance test and section 1 of this file. It checks:
- the acceptance test really passes
- the lane stayed inside its files
- no secrets or debug leftovers
- migrations are safe
- no false claims in UI copy

Merge only if the review passes and CI is green. Merge one PR at a time, oldest first, and have the next lane rebase after each merge.

**When subagents conflict:** the file owner wins. Route the request to the owner rather than letting two lanes edit one file.

**Keep at most 6 subagents running at once.** If CI or merges back up, pause starting new tasks until the queue clears.

---

## 6. Reporting to me

- **After every merge:** one line in the progress log (section 10).
- **Every evening at about 9pm ET,** a short update in this format:
  ```
  Shipped today: ...
  In progress: ...
  At risk (and proposed cut): ...
  Needs Rahbe: ...
  ```
- **Immediately:** anything that needs my yes (section 1), any lane that will miss its date, or any CI breakage on `course-ui` lasting more than an hour.

---

## 7. What only I can do (remind me if these block you)

- [x] Desmos production API key (T3). Set `VITE_DESMOS_API_KEY` in Railway (staging and production) and in my local `.env`
- [ ] Stripe account activated in live mode, plus live keys on launch day (B1)
- [ ] Run the production Postgres cutover on Dec 28 using the runbook (F7)
- [ ] Approve the course map and coverage review (Dec 22) before lessons are drafted against it
- [ ] Export Claude Design files into `/design`
- [ ] Confirm whether Kentucky's March 2027 ACT includes Science
- [ ] Review and publish lessons as Lane 5 drafts them
- [ ] Approve merging `course-ui` into `main` on Jan 15

---

## 8. Launch checklist (Jan 13-14)

- [ ] Full backend suite, `tsc`, `vite build`, and every Playwright project (desktop, phone, 1366x768) pass on `course-ui`
- [ ] Staging is a production-like build on Postgres, and every flow below works there:
  - [ ] waitlist signup with attribution
  - [ ] account signup, including the under-13 block and founding-100 match
  - [ ] onboarding with the Kentucky preset
  - [ ] ACT-DX1 → results → plan
  - [ ] a full ACT practice test with resume and score report
  - [ ] a lesson, a practice set, the review queue, a unit Boss Level, and every game that's placed in a lesson (each one creates skill events)
  - [ ] Desmos loads under the production CSP in the runner, in a Desmos lesson block and in the Desmos Playbook
  - [ ] predicted score on Progress, with the top 3 skills per section
  - [ ] the "next up" recommendation points to real published content (lesson, video or strategy unit) for a seeded weak student
  - [ ] upgrade to Pro with a Stripe test card, Ask a parent to pay, cancel in the portal
  - [ ] parent links by code and sees the dashboard
  - [ ] Actillion still works
- [ ] Every spec event from the lanes appears in the Event table
- [ ] Every published question, lesson and video carries the CONTENT_PLAN section 8 tags; the course map's coverage review shows no unexplained gaps
- [ ] `content/videos/manifest.csv` and its specs validate against the CONTENT_PLAN section 5 format (write a validator script and run it in CI)
- [ ] Backup restore drill passed in the last 48 hours
- [ ] No false claims, placeholder testimonials or "coming soon" on anything that's actually live
- [ ] `docs/BUILD_STATUS.md` reflects the true state, including what moved post-launch
- [ ] A written launch-day runbook: merge, migrate, switch Stripe to live keys, smoke test, and how to roll back

---

## 9. Start now

1. Commit this file as `docs/LAUNCH_PLAN.md` and `CONTENT_PLAN.md` as `docs/CONTENT_PLAN.md` on a new branch from `course-ui`.
2. Start F1 yourself.
3. In parallel, spawn the F3 (CI) subagent and Lane 5 (course map first).
4. Reply with your Phase 0 plan in 5 lines or fewer, then go.

---

## 10. Progress log

(Append one line per merge or decision: date, task ID, PR, one-line result. Decisions are marked Rahbe or orchestrator.)

- 2026-12-17 · F3 · #14 · CI on every PR to `course-ui`/`main`: backend tests on Postgres 16, tsc + unit tests + production build, Playwright smoke (about 3 min).
- 2026-12-17 · P0-docs · #11 · LAUNCH_PLAN, CONTENT_PLAN and the BUILD_STATUS audit added to `docs/`, with the cross-lane requests table.
- 2026-12-17 · F1 · #12 · `main` merged into `course-ui`. `/` stays the waitlist until launch (`LAUNCHED` in `routes.ts`); Actillion counts are exact on Postgres (row locks, race tests). 262 backend tests.
- 2026-12-17 · — · tag · `archive/prototype` → edf1dd5 (the `prototype` branch is kept until Rahbe approves deleting it).
- 2026-12-17 · F2 · #13 · Admin CSV import for waitlist signups: exact round trip, every skipped row reported, bulk insert. Deploy it before taking the cutover export.
- 2026-12-17 · L5-map · #15 · Course map approved by Rahbe and merged: 271 skills in 51 units, all 2,761 questions mapped. Idioms and paragraph ordering kept at low priority; U90/U99 whole-test unit IDs approved.
- 2026-12-17 · P1 · #21 · Pricing is Free and Pro $25/mo with no trial or Family plan; Founding 100 copy says "while spots remain" with no counter (Rahbe); Kentucky banner sits under the nav; every page has its own meta; no pay links before launch (orchestrator).
- 2026-12-17 · decision · — · Manifest status gets `planned` before `spec_ready`, and an empty status is invalid (Rahbe).
- 2026-12-17 · decision · — · Lesson videos play only when `status=published` and a Mux ID is set (orchestrator).
- 2026-12-17 · decision · — · Test and diagnostic answers reach the knowledge model once, when the attempt is graded (`apply_attempt`, called by Lane 2), not on every autosave (orchestrator).
- 2026-12-17 · decision · — · Game evidence counts at half weight, capped at 3 per skill per round and 10 per skill per day (orchestrator).
- 2026-12-17 · decision · — · Lane 1 does F7 before F6, because F6's migrations wait for K0 #20 and A1 #17; Lane 1 may add only indexes and constraints to other lanes' models in F6 (orchestrator).
- 2026-12-17 · decision · — · Unowned public pages and their copy go to Lane 4: FAQ, Parents, About, `exams.ts`, `Exam.tsx`, Blog, SiteNav, NotFound, the diagnostics and simulator links, `Showcase.tsx`, and the Ask Ace privacy lines in `Account.tsx` and `parent/*`; `legal.ts`, `Legal.tsx` and `Auth.tsx` go to Lane 3 (orchestrator).
- 2026-12-17 · decision · — · Course-map importers must not stop production from booting; they log the failure and continue, or run as a separate step. Running them on production needs Rahbe's yes (orchestrator).
- 2026-12-18 · F4 · #23 · Production security defaults: endpoints closed unless marked public, HSTS and HTTPS redirect, CSP (Desmos checked), per-client throttles behind Railway's proxy, shared DB cache, `/dev` pages dev-only. Follow-ups (cache size, `unsafe-eval` scope) go into #19.
- 2026-12-18 · decision · — · Video P4 holds strategy-unit UNIT videos, Playbook EXPs, and the idiom and paragraph-ordering videos; ACT Science stays P2 until Kentucky's test is confirmed (orchestrator).
- 2026-12-18 · decision · — · The Kentucky preset shows "March 2027 (exact date TBC)" with no day countdown until Rahbe gives the date; Lane 4 may add `test_preset`, `current_score` and `school` to `StudyProfile` after K0 (orchestrator).
- 2026-12-18 · decision · — · The predictor uses a predictive slip of 0.2× the BKT tracking slip, to be calibrated on spring 2027 Kentucky results (orchestrator).
- 2026-12-18 · L5-manifest · #22 · Video manifest (747 rows, `planned` status), interactives map, trap codes and gap report, with a validator that checks every video's unit against the course map, U90/U99 included.
- 2026-12-18 · A1 · #17 · First-touch attribution on waitlist and signup (`aptora_ft` cookie, 30 days); hardened against malformed cookies so it can't lock anyone out of signup.
- 2026-12-18 · N1-core · #19 · `track()` and `/api/events/` with an ops events page; PII stripped, anonymous events throttled, `purge_events`. Also F4 follow-ups: `unsafe-eval` removed site-wide (`csp_allow` per view), DB cache size, content validators in CI.
- 2026-12-18 · K0 · #20 · Course map in the database: 51 units, 271 skills, 214 prerequisites, all 2,775 questions tagged, answers untouched; importers for the course map, crosswalk and video manifest.
- 2026-12-18 · S2 · #27 · Home hub: daily goal ring and today's Actillion card on the dashboard.
- 2026-12-18 · decision · — · Rahbe approved: production deploys from a pinned `production` branch with sign-ups closed until launch, and the Railway health-check and restart settings move to the dashboard before Jan 1 (Rahbe).
- 2026-12-18 · decision · — · Games alone can't reach Mastered: game evidence is capped at p_known 0.90 (orchestrator).
- 2026-12-18 · decision · — · Lesson difficulty 1-2 is easy, 3 medium, 4-5 hard; the `desmos` lesson step is rendered by Lane 2 (orchestrator).
- 2026-12-18 · decision · — · No SAT full-length "Coming soon" teaser; SAT full-length tests aren't in launch scope (orchestrator).
- 2026-12-18 · KM-core · #18 · Knowledge model core: BKT per skill from practice, lessons, games and graded sittings (applied once, after submit); games capped at 0.90.
- 2026-12-18 · decision · — · An existing account that answers the A2 prompt as under 13 is deactivated and logged out; deleting it outright is Rahbe's call (orchestrator).
- 2026-12-18 · decision · — · Lessons get an additive draft/published status before the loader reads `course_drafts/`; drafts are hidden from students; ACT Science drafts stay unloaded until Rahbe confirms Kentucky includes Science (orchestrator).
- 2026-12-18 · decision · — · Founding 100 spots never reopen once 100 are granted; a late-imported earlier row gets none (the cutover copies the whole waitlist first) (orchestrator).
- 2026-12-18 · decision · — · Waitlist confirmation emails launch without double opt-in, with no marketing content and the per-IP throttle kept (orchestrator).
- 2026-12-18 · L5-p1-specs · #25 · 76 priority-1 video specs plus an originality scanner against the practice forms; facts sourced to act.org in `content/videos/facts.md`; specs stay drafts.
- 2026-12-18 · P0-log · #36 · Overnight report and Dec 18 progress log.
- 2026-12-18 · P1b · #26 · Remaining false claims removed site-wide (SAT lessons, Science/Writing, SAT full-length); goal 0 no longer reads as met or NaN%.
- 2026-12-18 · decision · — · Lane 4's queue is empty, so it drafts ACT Math lessons from rank 64; Lane 5 keeps English and Reading (orchestrator).
- 2026-12-18 · KM-predict · #30 · Behavior signals (pacing capped per item, blanks as a rate, careless errors only on known skills) and the score predictor with a composite range from summed variances.
- 2026-12-18 · decision · — · The recommender ships as #44 plus a KM-rec2 follow-up that completes the LAUNCH_PLAN §4 ranking, action ladder and behavior inserts; KM-rec2 goes before content feedback (orchestrator).
- 2026-12-18 · F7 · #34 · Production Postgres cutover runbook and rehearsal script (Rahbe runs it Dec 28): pinned `production` SHA, sign-ups closed, healthcheck 300 s, 30-minute rollback window, verified field by field in rehearsal.
- 2026-12-18 · Lane 1 · #42 · Trailing-slash URLs 301 to the canonical path (GET/HEAD only, open-redirect safe against 109 probes); Actillion invite links redirect in one hop.
- 2026-12-18 · decision · — · Lanes 1, 3 and 4 emptied their queues and now draft lessons: Lane 1 ACT-ENG, Lane 3 Reading, Lane 4 Math, Lane 5 BOTH-ENG then priority-2 specs; match questions get a server-side shuffle instead of hand reordering (orchestrator).
- 2026-12-18 · decision · — · The Kentucky preset may show "at least N weeks away" (true, not a day countdown); setting the exact date in PRESETS must reach students who already chose it (orchestrator).
- 2026-12-18 · T1 · #29 · Full-length and section ACT runner (timed sections, resume, review list, pinned score tables); every submit, save and start path locked against races; graded sittings update the knowledge model once, after commit.
- 2026-12-18 · A2 · #28 · Age gate (under 13 blocked at signup and closes an existing account), terms acceptance with version re-ask, privacy and terms drafts marked for legal review.
- 2026-12-18 · A5 · #31 · Founding 100: first 100 waitlist rows by created_at get permanent Pro, frozen in an append-only FoundingSpot table (exactly 100 under concurrency), matched only on a verified email; confirmation email via the kill-switched mail backend.
- 2026-12-18 · F6 · #38 · Composite and case-insensitive email indexes (built CONCURRENTLY, retry-safe), one diagnostic answer per question with a ledger-preserving dedupe, and IsStudent admitting only students everywhere.
- 2026-12-18 · decision · — · The originality scanner gains a canonicalizing --deep mode (term order, renamed variables, ×, superscripts, x/y swaps), ported from Lane 6's check; every lesson PR runs it before review (orchestrator).
- 2026-12-18 · KM-db · #35 · Knowledge model reads the course map from the database once K0's importers and crosswalk have run, falling back to the bundled fixtures (with a warning) on any partial load; identical results on 2,761 questions.
- 2026-12-18 · KM-fix · #61 · Game evidence strength (number of choices) set per game on the server, so a client can't inflate mastery.
- 2026-12-18 · Lane 1 · #48 · CI runs the marketing, attribution and home-hub Playwright specs (40 tests) against seeded Postgres; flakes show as flaky, real failures fail the job.
- 2026-12-18 · decision · — · Parent link codes stay 6 characters as Rahbe decided; brute force is handled by per-student and per-IP daily guess caps and a separate join throttle (orchestrator).
- 2026-12-18 · decision · — · The dashes-and-parentheses lesson (BOTH-ENG-U03-S06) uses real dashes in its passage, stem and choice text through a one-lesson validator allowlist; explanations stay dash-free (orchestrator).
- 2026-12-18 · decision · — · Billing: a free user gets one full-test sitting and can always resume it; `trialing` no longer counts as Pro; `past_due` keeps Pro during Stripe's retry window; a canceled subscription can never be revived by a later event (orchestrator).
- 2026-12-18 · decision · — · The made-up-study note is required only for invented data framed as a real study, survey or person; unnamed hypotheticals (a club, a town) don't need it (orchestrator).
- 2026-12-18 · T3 · #32 · One shared Desmos calculator in a same-origin frame (the only page allowed unsafe-eval), graphing/scientific toggle, per-question graphs saved on the server and locked after grading; no key, no button.
- 2026-12-18 · T-e2e · #43 · ACT-DX1 Playwright spec fixed (time-based polling, single skip click, strict heading match); 13/13 three runs in a row on fresh seeds.
- 2026-12-18 · decision · — · The College Board SAT stem wording is replaced with in-house stems in every lesson ("Which choice correctly completes the text?"); the 72 stock-stem whitelist rows go (orchestrator).
- 2026-12-18 · decision · — · One exact made-up-study note string everywhere; variants are switched to it (orchestrator).
- 2026-12-18 · L5-strategy · #33 · ACT strategy units (U00), Desmos Playbook and Test Week as draft lessons; originality scanner with a canonicalizing --deep mode and a hard ban on College Board's SAT stem.
- 2026-12-18 · L5-lessons · #40 · First 8 ranked draft lessons (ACT English and BOTH Reading), keys solved twice.
- 2026-12-18 · L5-lessons · #53 · Next ranked draft lessons (ACT English U03 and BOTH/ACT Reading), 83 keys solved twice; every invented study carries the made-up note.
- 2026-12-18 · decision · — · Daily plan budget is max(remaining minutes, 10) until the goal is met, then the plan is empty (next-up still offers one optional pick); strategy lessons stay available in test week; content feedback = the weekly item/lesson stats job and ops page (orchestrator).
- 2026-12-18 · decision · — · The predicted ACT score card stays hidden until the student has taken the ACT diagnostic (orchestrator).
- 2026-12-18 · F8 · #39 · Scheduled jobs (digests and Actillion) run via run_cron with per-job advisory locks, catch-up windows for missed sends, failed sends mark the run failed; migrate --check --plan in cron.sh.
- 2026-12-18 · F7b · #54 · Cutover runbook polish: rehearsal refuses a busy port and only stops its own server; crosswalk runs last in start.sh.
- 2026-12-18 · decision · — · Ask Ace (the in-app AI tutor nav and page) is hidden for launch, since the AI tutor comes after launch; copy no longer mentions tutor chats (orchestrator).
- 2026-12-18 · decision · — · College Board's SAT transitions stem is banned too, and both banned stems are replaced in the existing SAT lesson, practice and diagnostic content (stem text only, no key or id changes) (orchestrator).
- 2026-12-18 · L5-lessons · #63 · Nine more BOTH-ENG draft lessons, including dashes and parentheses (one-lesson dash allowlist in the validator); keys solved twice.
- 2026-12-18 · L5-lessons · #72 · The remaining nine BOTH-ENG draft lessons; every BOTH-ENG skill now has a draft.
- 2026-12-18 · P1c · #46 · Removed tutor-chat claims from parent, account and email copy (the AI tutor is post-launch).
- 2026-12-18 · decision · — · Boss Level opens a U04 review now that distribution questions are tagged correctly (at least 6 U04-S01 items), as the boss-unit design intends (orchestrator).
- 2026-12-18 · A2b · #66 · Account hardening: under-13 closure signs out every device, waitlist privacy text covers role and quiz score, founding and linked emails locked in admin, linked accounts get Pro at once.
- 2026-12-18 · decision · — · Parent-link guess caps: 10 failed tries per student per day stays; the per-IP cap rises to 200 per day so one student can't lock out a school network; counters are atomic (orchestrator).
- 2026-12-18 · decision · — · Refunds for canceled duplicate or orphan subscriptions stay manual (audited, payer emailed) until Rahbe decides on automatic refunds; Stripe events without our environment marker are ignored (orchestrator).
- 2026-12-18 · decision · — · Desmos lesson steps are practice-only and not scored on the server for launch (a forged result changes nothing); a server-graded check is post-launch (orchestrator).
- 2026-12-18 · decision · — · Stripe events for an inactive (suspended or closed) user are recorded and audited for manual review, never auto-canceled; closures cancel through on_close (orchestrator).
- 2026-12-18 · T5 · #69 · ACT score report: 1–36 section and composite scores labelled practice estimates, per-skill breakdown and answer review; other students get 404.
- 2026-12-18 · T3b · #74 · Desmos follow-ups: graph-only rows don't count as answers, panel stays on screen, graph saves when leaving mid-section.
- 2026-12-18 · T3c · #83 · Graph saves up to 256 KB (413 above), the 200k state limit is now reachable, and an oversized graph shows an amber bar instead of wiping the last save.
- 2026-12-18 · decision · — · The ACT score report shows the full answer key and explanations even though A01 can be retaken; accepted for launch (practice forms), revisit post-launch (orchestrator).
- 2026-12-18 · C5 · #37 · Game catalog: all 13 games wired to skills (launch 3 first), distributing items tagged U04-S01 incl. Unicode minus, U04 Boss Level review opens.
- 2026-12-18 · F8b · #77 · Scheduled-job edge fixes: digests stop cleanly when email is switched off mid-run, a failed report releases its claim, rehearsal runs use per-run PID files.
- 2026-12-18 · decision · — · The tutor API is gated server-side behind a FEATURE_TUTOR setting (404 when off) for launch, not only hidden in the UI (orchestrator).
- 2026-12-18 · decision · — · Lessons describe the SAT transitions question in our own words and never claim our reworded stem is what the real test says (orchestrator).
- 2026-12-18 · L3-read · #68 · 11 Reading draft lessons with the fact_as_opinion trap code; content review solved a 25% sample blind (33/33 keys matched).
- 2026-12-18 · decision · — · Invented people quoted in news-style practice passages also carry the made-up-study note (orchestrator).
- 2026-12-18 · decision · — · Stock official-test stem wording (e.g. 'the paragraph would primarily lose') is replaced with our own phrasing, same as the College Board stems (orchestrator).
- 2026-12-18 · decision · — · Graph save cap is 3 × 200k chars + 4 KB (about 600 KB) so a valid 200k-character UTF-8 state is never refused (orchestrator).
- 2026-12-18 · L2-drafts · #49 · Lesson and deck draft/published status: drafts hidden from students, tutor, saves and review; ops publishes a lesson with its own draft questions.
- 2026-12-18 · KM-rec · #44 · Recommender: ranked next picks from knowledge, diagnostics and pacing.
- 2026-12-18 · KM-plan · #47 · Daily plan v1 capped to the student's goal minutes, no cross-exam picks.
- 2026-12-18 · KM-rec2 · #51 · One timed set per section, 90-day history window for picks.
- 2026-12-18 · KM-feedback · #56 · Content feedback stats (knowledge_item_stats) with streaming, 12-report retention, CSV formula guard.
- 2026-12-18 · KM-backfill · #57 · knowledge_backfill rebuilds student knowledge from history (students only, locked per user).
- 2026-12-18 · KM-progress · #60 · Progress page: predicted ACT score card, habit buttons start timed sets.
- 2026-12-18 · L6-tests · #85 · 32 property tests for BKT bounds, play caps, game ceiling and provider fallback.
- 2026-12-18 · decision · — · Brand blue #3478F6 text on white (4.07:1) is left as is pending Rahbe; the accessibility spec reports it without failing (orchestrator).
- 2026-12-18 · L5-stems · #79 · Replaced both College Board stems with our own wording in lessons, practice and the SAT diagnostic; lessons describe the real question without quoting it; the ban scan now joins split string literals and covers .csv and .txt.
- 2026-12-18 · decision · — · 'The racing game' at launch is Kart Race; the games catalog lists A or B, Beat Ace and Kart Race first, with the daily game pick kept stable (orchestrator).
- 2026-12-18 · CI-fix · #98 · Fixed red course-ui: ProviderFallbackTests stub DatabaseProvider.load so they stay database-free (reviewed by orchestrator: one test file, CI green).
- 2026-12-18 · decision · — · billing.inactive_payer is audited once per (subscription, status) state, so a mid-subscription suspension is still flagged (orchestrator).
- 2026-12-18 · L1-act-eng · #64 · 21 ACT English draft lessons; content review 55/55 sampled keys matched; lesson validators now run in the normal test suite.
- 2026-12-18 · decision · — · Trap codes must fit the lesson's test and section; a validator warning lands first and becomes an error once open lesson PRs are clean (orchestrator).
- 2026-12-18 · F7c · #90 · Rehearsal script hardening: signal traps clean up under dash, a WORK dir with a live server is refused.
- 2026-12-18 · decision · — · SECURE_SSL_REDIRECT fails closed: only 0/false/no/off turn it off; unknown values turn it on with a warning (orchestrator).
- 2026-12-18 · decision · — · General math trap codes (arithmetic_error, off_by_one, order_matters, with_replacement) are BOTH, not ACT-only; shared error types get the other section's skills added to their row rather than a duplicate code (orchestrator).
- 2026-12-18 · L1-act-math · #81 · 9 ACT Math draft lessons (ranks 179–187), bottom-up; content review 27/27 sampled keys matched.
- 2026-12-18 · L6-act-math · #65 · 24 ACT Math draft lessons; content review 57/57 sampled keys matched; a near-copy of a form quadratic was rewritten and 28 mislabelled trap choices retagged.
- 2026-12-18 · P1d · #78 · Ask Ace hidden behind FEATURE_TUTOR: all tutor routes 404 when off, no Tutor chunk or button in the default build, ops tutor test gated.
- 2026-12-18 · decision · — · #41 round-2 fixes (preset kept on profile save, profile form sends test_preset, backfill limited to TEST_DATES) get a fresh reviewer pass before merge, not an orchestrator delta check; first in line for the next reviewer slot (orchestrator).
- 2026-12-18 · A2c · #89 · Privacy policy explains the ref= referral code is saved with the waitlist signup or account.
- 2026-12-18 · C5b · #91 · Boss Level follow-ups: DISTRIBUTES handles en dash and ×/·, U04 pool test, per-unit end lines.
- 2026-12-18 · L2 · #94 · Boss Level link on course-map unit pages (unit payload returns its code).
- 2026-12-18 · L6-both-math · #84 · BOTH Math U10 right-triangle lesson drafts (S02–S05); review passed with one low (u10-s02-m-solve-x choice 2 trap code) left for Lane 6.
- 2026-12-18 · L1-traps · #104 · ACT-MATH-U05-S05 mastery-compare: two Reading trap codes retagged to wrong_quantity (orchestrator verified the 2-line trap-only diff).
- 2026-12-18 · decision · — · traps.csv merge order: no other trap-touching PR merges while a big lesson PR (#52) is mid merge-up; it goes in first (orchestrator).
- 2026-12-18 · T3d · #88 · Desmos polish: graph size counted the way the frame counts it, refused saves show the amber bar.
- 2026-12-18 · L2 · #100 · record_study fires daily_goal_hit live, once per day, with no double fire.
- 2026-12-18 · L1-read · #75 · Last four ACT Reading draft lessons (ranks 205–208); the Fairview passage carries the exact made-up-study note.
- 2026-12-18 · L5-lessons-math · #52 · 44 BOTH Math draft lessons (Lane 4); content pre-check 76/76 keys matched; every trap code is a MATH code.
- 2026-12-18 · L4-e2e · #97 · Launch games listed first (A or B, Beat Ace, Kart Race) with the daily pick unchanged; e2e for the catalog, U04 Boss Level and tonight's merges.
- 2026-12-18 · N2 · #92 · Accessibility audit: axe spec passes 10/10 at desktop and 375px, keyboard-only flows pass, slate text darkened for contrast (brand colours untouched); brand-blue small text left for Rahbe.
- 2026-12-18 · L2 · #58 · Course-map draft loader: drafts pass the graders' checks before loading, a desmos step kind, shuffled match columns, no empty course slugs in links.
- 2026-12-18 · decision · — · A profile save that sends back the student's saved test_date without test_preset keeps the saved preset and skips the calendar check (so off-calendar and retired dates still save) (orchestrator, from #41 review).
- 2026-12-18 · L2-both-math · #82 · 8 BOTH Math draft lessons (U08 statistics, U10-S08, U11-S05); keys 29/29; new math trap codes incl. misread_association.
- 2026-12-18 · C-traps2 · #102 · Trap codes outside their section fixed (33 on course-ui plus review retags); general math codes made BOTH; 0 warnings on course-ui.
- 2026-12-18 · C-traps · #101 · Lesson validator warns when a trap code doesn't fit the lesson's test and section; becomes an error once #87 is clean.
- 2026-12-18 · T3-block · #73 · Desmos lesson block: inline calculator, graph checks and a typed fallback in lessons (practice-only).
- 2026-12-18 · L3-tests · #76 · 182 edge tests for K0, KM-core and A1 plus the K0 isdigit fix; one expectedFailure (N1 event name) stays until #80 merges, and #80 must drop it in the same push.
- 2026-12-18 · L1-both-math · #87 · 6 BOTH Math middle lessons (U06-S07, U06-S04, U06-S03, U05-S03, U04-S06, U03-S04); keys solved twice; every trap code is a MATH code.
- 2026-12-18 · L1-traps2 · #105 · ACT-MATH-U04-S02: Science code wrong_axis replaced by new MATH code wrong_transform_axis.
- 2026-12-18 · S1 · #41 · Onboarding test-date presets with the Kentucky state ACT (March 2027, date TBC); profile saves keep the preset; migrations 0020/0021; three review rounds.
- 2026-12-18 · Rahbe decisions (morning):
  - Billing stays in. Rahbe adds Stripe test keys today. Finish linking and billing (#45, #50, #55). Decision point is Jan 8: if checkout isn't solid by then, launch Free plus Founding 100 on Pro, and turn checkout on later.
  - Parked until after Jan 15: N3 (#99), the Kentucky page (#93), and the T3 polish PRs (#103, #106). T8 (#70) stays, because Kentucky students use school Chromebooks.
  - Kentucky: keep "March 2027, exact date TBC". Science stays "coming soon", and the 5 Science drafts stay unloaded. Never promise Science in copy.
  - Publishing is approved by unit, in the recommender's order: strategy and Test Week first, then the top-ranked skills. Build a publish queue in the ops console, one unit at a time, showing each lesson, its questions, answer keys and both solvers' work, with a "publish unit" button. Each unit shows a random 10% sample to spot-check first.
  - Delete deactivated under-13 accounts outright, with their data.
  - Delete the `prototype` branch; the `archive/prototype` tag stays. Done 2026-12-18 by the orchestrator.
  - A parent can pay through a student's pay link without linking first. Unlinking doesn't cancel the subscription.
  - Terms: draft plain-language Free and Pro terms (price lock, cancel anytime, refunds) in `legal.ts`, marked draft. Rahbe gets them reviewed before live keys.
  - Brand blue: keep `#3478F6` for buttons, big text and graphics. Add a darker blue for small text only, passing 4.5:1 on white.
  - Cutover runbook: add explicit steps for the profile check (no user without a profile) and for running `knowledge_backfill` after deploy.
- 2026-12-18 · Orchestrator: no second-solver work was saved with the 211 loadable drafts. Lane 5 re-solves every question twice, in queue order, and stores both solvers' work for the publish queue.
- 2026-12-18 · Orchestrator: a local walkthrough of `course-ui` (`docs/walkthrough-2026-12-18.md`) found 11 issues. They are queued across lanes 1, 2, 4 and 6 (see `docs/BUILD_STATUS.md` §8).
- 2026-12-18 · P0-log · #108 · Overnight Dec 18 report, progress log and BUILD_STATUS update.
- 2026-12-18 · F7d · #110 · Startup load order (`load_content` after the course-map import, so a fresh database loads the drafts), runbook steps B6a (profile check) and B6b (`knowledge_backfill`), configurable dev API proxy.
- 2026-12-18 · L5-solve-1 · #109 · Two-solver work for the strategy and Test Week units, plus `solutions_check.py` for the solutions files.
- 2026-12-18 · L5-p2-read · #96 · 82 priority 2 Reading video specs; generic stem frames ruled OK.
- 2026-12-18 · L5-solve-2 · #113 · Two-solver work for the top-priority content lessons.
- 2026-12-18 · T2 · #62 · Test tools on the ACT runner and ACT-DX1: extended time, answer eliminator, highlighter, timer hide; migration `learning/0022_attempt_tools`.
- 2026-12-18 · A3 · #80 · Non-ASCII digits rejected wherever the API parses numbers.
- 2026-12-18 · B1 · #50 · Stripe test mode: Pro through verified webhooks, `has_pro` gating helpers. No live keys.
- 2026-12-18 · L5-solve-3 · #117 · Two-solver work for priority ranks 102 to 148.
- 2026-12-18 · L5-solve-4 · #120 · Two-solver work for priority ranks 149 to 196.
- 2026-12-18 · L5-dragon-note · #121 · Made-up note on the Dragon printer vignette.
- 2026-12-18 · Lane 1 · #111 · `purge_under_13`: deletes closed under-13 accounts and their data (dry run by default). Rahbe runs it on production after reviewing the dry run.
- 2026-12-18 · Lane 1 · #116 · ACT diagnostic and runner time count toward the daily goal and streak (walkthrough 5); Desmos calculator on ACT-DX1 Math (walkthrough 4).
- 2026-12-18 · L5-solve-5 · #125 · Two-solver work for the last 463 non-Science questions: all 2,079 non-Science questions now have both solvers' work.
- 2026-12-18 · C-traps · #122 · A trap code from another section is now a validator error.
- 2026-12-18 · OPS-publish · #112 · Ops publish queue: one unit at a time, 10% spot-check sample, both solvers' work, publish unit.
- 2026-12-18 · F7d · #115 · Course-drafts STARTUP WARNING when the course map is skipped; local API on port 8001.
- 2026-12-18 · OPS-500s · #123 · Ops console returns 400s instead of 500s for odd dates, flag ids and publish errors.
- 2026-12-18 · Linking · #45 · Parent linking code, invite link, parent delete-account control.
- 2026-12-18 · P1e · #114 · Darker text blue `blue-ink` (#1a66f5, 4.93:1 on white) for small text, `/app` and `/parent` redirects, in-app 404, game cards show each game's skill area, ACT pre-selected in onboarding (migration `learning/0023`), Science copy reads "coming soon".
- 2026-12-18 · C-science-last · #119 · ACT Science is never the up-next lesson (walkthrough 3).
- 2026-12-18 · L5-kestrel · #127 · Kestrel-point rewritten; interested-spot wording fixed.
- 2026-12-18 · L5-p2-math · #107 · Priority 2 Math video specs, part 1: BOTH-MATH U01 to U07 (139 of 306).
- 2026-12-18 · T8 · #70 · Playwright at 1366x768 (Chromebook) for the runner and ACT-DX1. Its CI step is #128, which waits for Rahbe (workflow file).
- 2026-12-18 · Lane 1 · #126 · #116 follow-ups: save timeout, last-change time for timed-out sections, extended-time cap test; migration `learning/0024` after 0023.
- 2026-12-18 · W6 · #124 · A wrong answer never raises a skill's knowledge, so a near-zero section can't raise the predicted score (walkthrough 6); the prediction is labelled "Skill-based estimate" with the answers and skills behind it.
- 2026-12-18 · OPS-publish-2 · #129 · Publish queue follow-ups: content-hash stale check, archived drafts, early skill check, throttle.
- 2026-12-18 · C-originality · #132 · `check_originality` no longer reports lesson IDs as copied content.
- 2026-12-18 · decision · — · The under-13 purge leaves audit records as they are; older audit events keep the email they recorded (Rahbe: "Leave audit as is").
- 2026-12-18 · decision · — · Solutions files: a disagreement a reviewer has settled keeps `agree: false` and adds `resolved: {by, note}` with a non-empty note; `resolved` is refused on agreed entries (orchestrator, #125).
- 2026-12-18 · decision · — · The lanes' GitHub token can't merge PRs that touch `.github/workflows/`. Those PRs are titled "[needs Rahbe]" and Rahbe merges them (orchestrator).
- 2026-12-18 · decision · — · The shared throwaway test Postgres runs with `max_wal_size=64MB` to keep its WAL small on the nearly full disk (orchestrator).
- 2026-12-18 · decision · — · Content rulings: generic, unnamed math word problems don't need the made-up note; named invented places, people or studies told as fact do. "Which choice best accomplishes this goal?" is allowed as a generic stem frame (orchestrator, #96 review).
- 2026-12-18 · decision · — · Pro gating stays off while billing is unavailable, so nothing is locked behind a checkout students can't use (orchestrator, #130 review).
- 2026-12-25 · merged · L2 · SAT form contract and validator (#154), SAT adaptive practice-test runner (#163), and SAT forms S01 to S06, S09 to S13 and S20 (#162, #164 to #172, #176, #181, #186, #188, #202): 12 forms in `course-ui`, all `status: draft`. Forms S07, S08, S14 to S19 failed their re-review and stay open with findings on each PR.
- 2026-12-25 · merged · L3 · SAT-DX1 hardening (#175): server clock, extended time, Desmos in Math, eliminator, highlighter.
- 2026-12-25 · merged · L3 · Next-up card, plan v1 and diagnostic priority links use the live knowledge model (#179). Plan v1 is on by default in code; an ops-console flag row can switch it off.
- 2026-12-25 · merged · L5 · Student-experience sweep, round 1 (#189 to #200): Learn tab lists the course-map units; home, onboarding and results simplified; recommender never picks a locked lesson and its plan matches the results page; lessons interleave checks with teaching and show computed minutes; phone layouts for the diagnostic and full tests; lesson ending and mastery check; practice sets vary; progress, games and review copy. Findings log: `~/Downloads/aptora-ux-sweep/findings.md` on the Mac mini (not in the repo).
- 2026-12-25 · merged · L5 · Sweep round 2 (#201, #203): results "Start my plan" stays visible on phones, home shows the next step once, chapters number from .1, the mastery check avoids the lesson's own questions, placeholder videos show no minutes.
- 2026-12-25 · decision · — · The lesson loader (`load_course_drafts`) now reorders steps and remaps saved progress (#193, #200). Deploy it off-hours once students exist: an answer sent from a lesson left open across the deploy can land on a different check.
- 2026-12-25 · decision · — · Lesson minutes are computed (words at 180 wpm, playable videos, 45 s a question). They rise when videos publish; 102 lessons will then exceed 20 minutes (list in #193) and are candidates for splitting.
- 2026-12-25 · open · — · For Rahbe: whether a copied solver write-up blocks a SAT form when both blind solvers reached the key; sign-up is 8 screens before the first question; the old course details page is very long on phones; the ACT practice bank's answers are B-heavy (9 of 14).
