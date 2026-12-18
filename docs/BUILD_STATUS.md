# Aptora build status

Audit date: 2026-12-17. Read-only audit of `github.com/RahbeA/aptora-prep`.

Branches audited, from `git fetch --all`:

| Branch | Tip | Notes |
|---|---|---|
| `origin/main` | `5beb1cd` | Production |
| `origin/prototype` | `edf1dd5` | |
| `origin/course-ui` | `6649837` | |
| `origin/claude/import-signups-csv` | `1136b8c` | |

The other `claude/*` branches are already merged into main.

How it was checked:
- Each branch was exported with `git archive` into a scratch folder.
- Each branch ran `check`, `makemigrations --check`, `showmigrations`, its test suite, `tsc` and `vite build`, in its own virtualenv against a **copy** of the local database.
- Content was counted in the local `backend/db.sqlite3`, which holds the `course-ui` schema with all content loaded.

Evidence paths are relative to the repo root. Each row names the branch the evidence is on.

---

## 1. Summary

- **About a third of the P0 scope is built, but it is split across two branches that have never been merged.**
  - `main` (production) has the waitlist, Actillion and the free mini-diagnostics.
  - `course-ui` (16 commits on top of `prototype`, 33 behind `main`) has the real app: accounts, parent linking, the course player, 8 question kinds, 11 simulators, 13 games, ACT-DX1/SAT-DX1, practice, review, the ops console and CMS.
- **Of 50 P0 spec items:**

  | Status | Count |
  |---|---|
  | Done | 4 |
  | Partial | 34 |
  | Missing | 10 |
  | Unclear | 2 |

  Most "Partial" items have working code that falls short of the spec in specific ways (listed in the table).
- **The content is ahead of the product.**
  - 20 ACT forms are loaded: 2,620 questions, Math 4-choice, with estimated scoring tables.
  - There is **no full-length test runner** to sit them in.
  - There is **no Desmos**, **no billing**, **no COPPA/age gate**, **no teacher role**, and **no analytics** (the client tracker is a no-op).
- **Single biggest blocker:** the app on `course-ui` is not on `main`, and it cannot ship until it is.
  - `course-ui` refuses SQLite when `DEBUG` is off, so merging it **forces the Postgres cutover** in the same step.
  - Auth, onboarding, billing, the test runner and everything else build on that merged, Postgres-backed base.
- **Biggest build item after that:** the Enhanced ACT test runner (full-length sittings, tools, Desmos, accommodations, paper mode). The schema exists but no endpoint or page uses it.

---

## 2. What exists today

### 2.1 Architecture

- **Backend:** Django 5.2 + DRF 3.16, served by gunicorn and WhiteNoise. One Railway service (`Dockerfile`, `railway.json`, `deploy/start.sh`).
- **Frontend:** React 19 + TypeScript 7 + Vite 8 + Tailwind 4, prerendered to static HTML.

| Topic | `main` | `course-ui` |
|---|---|---|
| Django apps | `waitlist`, `actillion` | `accounts`, `contact`, `family`, `learning`, `ops`, `waitlist`. **No `actillion`.** |
| Database | SQLite only (WAL, `SQLITE_PATH`), `backend/config/settings.py:75-88` | Postgres via `DATABASE_URL`. SQLite is only allowed with `DEBUG=1` (`backend/config/settings.py:119-150`). Cutover tooling exists: `pg_preflight`, `pg_verify_cutover`, `pg_reset_sequences`, `scripts/sqlite_to_postgres.sh`, `docs/postgres-cutover.md`. |
| Auth | None | Django **session** auth. Email/password is native Django. Google sign-in uses the Firebase JS SDK popup; the ID token is verified **once** at `POST /api/auth/google/` with `google-auth` (`backend/accounts/google.py:46-85`), not `firebase_admin`. After that, a Django session cookie is used. Tokens are **not** verified per API call. |
| Frontend routing | Hand-rolled path switch (`frontend/src/App.tsx`, `routes.ts`); every page prerendered with its own OG tags | `react-router` 8 with lazy app pages; marketing pages prerendered, `app.html` shell served by Django (`frontend/src/App.tsx:80-163`) |
| Email | Resend HTTP API (team alert only) | Resend/SMTP/console behind an ops kill switch (`settings.py:235-248`) |
| AI | `anthropic` SDK used by `actillion_generate` to draft puzzles (`backend/actillion/drafts.py`) | Tutor settings exist, but `_call_provider` always raises "not configured" (`backend/learning/tutor.py:37-43`) |
| CI | None (no `.github/workflows`) | None |

### 2.2 How the branches relate

```
7e552af (merge-base, 2026-11-29 "Prep for Railway deploy")
 ├── main: +33 commits (Actillion phases 1-4, mini diagnostics, score reveal, Ace opponent, signup alert emails, waitlist source fields)
 └── prototype: +1 commit (edf1dd5 "Full app on prototype")
      └── course-ui: +15 more (question player, lesson blocks, 11 sims, game kit, 4 quick games, course kit, Playwright suite)
```

- **`prototype` is fully contained in `course-ui`.** `course-ui` is the branch to build on.
- **`claude/import-signups-csv`** adds an admin "Import signups from CSV" (the inverse of the existing export). It is not merged, and it is needed for the Postgres cutover.

**Only on `main`:**
- `backend/actillion/`
- `backend/waitlist/notify.py` and its email template
- `waitlist/migrations/0002_source_content.py`
- `frontend/src/actillion/`, `frontend/src/diagnostics/`, `components/{diagnostic,sims}/`
- `public/privacy.html`, `public/terms.html`
- `design/actillion/`, `docs/actillion/`
- The ChatGPT business verification meta tag in `index.html`

**Only on `course-ui`:**
- Everything listed in 2.3 and 2.5
- `docker-compose.yml` (Postgres)
- `docs/codebase-brief.md`, `docs/course-system.md`, `docs/course-ui-progress.md`

**Expected merge conflicts:**
- Backend: `backend/config/settings.py`, `backend/config/urls.py`, `requirements.txt`
- Frontend: `App.tsx`, `routes.ts`, `main.tsx`, `entry-server.tsx`, `scripts/prerender.mjs`, `index.css`, `components/Logo.tsx`
- Tooling: `package.json`, `package-lock.json`, `playwright.config.ts`

`course-ui` moved the old landing components to `components/waitlist/*`, so main's Actillion and diagnostic imports will need re-pointing. No migration conflicts: waitlist `0002` exists only on `main`. Estimated 1 to 2 days.

### 2.3 Models (`course-ui` unless noted)

| App | Models | Notes |
|---|---|---|
| `accounts` | `Profile`, `Notification`, `EmailCode`, `GoogleIdentity` | **Profile** (1:1 User): `role` (student/parent only), `grade`, `email_verified`, `prefs` JSON. **No birthdate.** **Notification**: unique (user, key). **EmailCode**: 6-digit code stored as HMAC, 15 min, 5 tries. **GoogleIdentity**: Firebase uid, unique. |
| `waitlist` | `WaitlistSignup` | `first_name`, `email` (unique), `role` (student/parent/educator), `signup_location`, `utm_source/medium/campaign`, `referrer`, `referred_by_code`, `created_at`. `main` also has `source_content`, `source_score`. |
| `contact` | `ContactMessage` | name, email, topic, message, handled |
| `family` | `ParentLink`, `DigestLog` | **ParentLink**: parent FK, student FK (nullable), `student_name`, `email`, `status` (pending/active/declined/cancelled/ended), `share` JSON with 5 categories, timestamps. **DigestLog**: unique (user, kind, period). |
| `learning` (content) | `Section`, `Domain`, `Chapter`, `Skill`, `PracticeForm`, `PracticeFormSection`, `DiagnosticForm`, `DiagnosticModule`, `TrapCode`, `Passage`, `Question`, `ScoreTable`, `Lesson`, `FlashDeck`, `FlashCard`, `GameItem` | Chain: Section → Domain → Chapter → Skill (M2M prerequisites). **Question** has: skill FK, `kind` (8), `difficulty`, `distractors` JSON (choice → trap code), `subskill_code`, `reporting_category`, `tags` JSON, form/diagnostic/passage FKs, `archived`, `console_edited`. **No Desmos-able field.** **ScoreTable**: raw_to_scale per form section, `is_estimated`. |
| `learning` (progress) | `StudyProfile`, `Attempt`, `AttemptSection`, `SkillMastery`, `DailyActivity`, `LessonProgress`, `Answer`, `PracticeSession`, `ReviewItem`, `TutorConversation`, `TutorMessage`, `PersonalGoal`, `Achievement`, `CardState`, `GameRound`, `ObbyRun` | **StudyProfile**: exam, test_date, target_score, study_days, daily_minutes, xp, onboarded. **Attempt**: kind diagnostic/full_length/section, answers JSON, time_left. **AttemptSection is unused.** **Answer**: user, question, attempt, choice, response, confidence, correct, source, time_ms, guessed. **ReviewItem**: clears after 2 correct on different days. **GameRound**: score only, no per-skill data. |
| `ops` | `AdminAccount`, `AdminInvite`, `AdminSession`, `AuditEvent`, `AuditPin`, `SavedSearch`, `RevealGrant`, `SiteConfig`, `FeatureFlag`, `JobRun`, `ErrorEvent`, `ContentDraft`, `ContentVersion` | Separate admin identity with TOTP; append-only audit log; CMS drafts and versions |
| `actillion` (**main only**) | `Template`, `Prompt`, `Answer`, `WrongAnswer`, `Puzzle`, `PuzzlePrompt`, `AnswerCount`, `PuzzlePromptStat`, `Player`, `Friendship`, `Play`, `Round`, `RejectedText`, `DailySnapshot` | Anonymous cookie player, no user FK |

### 2.4 API endpoints

Auth is Django session plus CSRF unless noted. "Student" means `IsAuthenticated` + `IsStudent`, which is any non-parent user, including users with no profile.

| Method | Path | Auth | What it does |
|---|---|---|---|
| GET | `/healthz` | none | Liveness |
| GET | `/api/status/` | none | Maintenance flag, banner, feature flags (`course-ui`) |
| POST | `/api/waitlist/` | none; throttle 60/h; honeypot | Join waitlist. `main` adds source fields and a team alert email. |
| POST | `/api/contact/` | none + CSRF; 10/h | Contact form |
| GET | `/api/auth/me/` | none | Current user; sets CSRF cookie |
| POST | `/api/auth/signup/`, `login/`, `logout/` | none; signup 20/h, login 20/min | Email/password; signup sends a verification code |
| GET | `/api/auth/providers/` | none | Public Firebase web config |
| POST | `/api/auth/google/` | none; 20/min | Verify Firebase ID token, then sign in or sign up (role, grade, agree) |
| POST | `/api/auth/google/link/`, `google/unlink/` | signed in | Link or unlink Google |
| POST | `/api/auth/verify/`, `verify/resend/` | signed in | Email code |
| POST | `/api/auth/password/forgot/`, `password/reset/check/`, `password/reset/`, `password/change/` | mixed | Password reset and change |
| POST | `/api/auth/account/`, `account/delete/`, `prefs/` | signed in | Update account, hard self-delete, preferences |
| GET | `/api/auth/export/` | signed in | JSON data export |
| GET/POST | `/api/auth/notifications/`, `read/`, `count/` | signed in | In-app notifications |
| GET, POST | `/api/learning/summary/`, `profile/` | student | Dashboard; onboarding / study profile |
| POST | `/api/learning/diagnostic/start/`, `act-diagnostic/start/` | student | Start or resume a diagnostic |
| GET/POST/PUT | `/api/learning/act-diagnostic/<id>/`, `begin/`, `answer/` (PUT), `submit-module/`, `results/` | student; `learning` throttle | ACT-DX1 with a server clock, autosave per answer, adaptive M2 |
| POST, GET | `/api/learning/act-diagnostic/reset/`, `<id>/debug/` | student; 404 unless DEBUG | Dev helpers |
| GET/POST | `/api/learning/attempts/<id>/`, `save/`, `submit/`, `results/` | student | SAT-DX1 runner, autosave, grading |
| GET | `/api/learning/courses/`, `courses/<slug>/`, `units/<slug>/`, `units/<slug>/cheatsheet/`, `chapters/<slug>/`, `lessons/<slug>/` | student | Course tree |
| POST | `/api/learning/lessons/<slug>/progress/`, `check/`, `complete/` | student | Lesson progress, graded checks, XP |
| GET | `/api/learning/skills/`, `skills/<slug>/` | student | Skill map |
| GET/POST | `/api/learning/practice/`, `practice/questions/`, `practice/questions/<id>/save/`, `practice/sessions/`, `sessions/<id>/`, `answer/`, `flag/`, `finish/` | student | Practice bank, 9 session modes; "flag" only bookmarks |
| GET | `/api/learning/review/` | student | Mistake review |
| GET/POST | `/api/learning/tutor/…` | student; messages 60/h | Ace tutor; **returns 503 (no AI provider)** |
| GET | `/api/learning/assessments/`, `progress/`, `goals/`, `achievements/`, `flashcards/`, `games/`, `games/<slug>/items/`, `obby/`, `search/` | student | Reads |
| POST | `/api/learning/goals/personal/…`, `flashcards/rate/`, `games/<slug>/rounds/`, `obby/start/`, `obby/finish/` | student | Writes. Game scores and coins are **client-reported**, only capped. |
| GET/POST | `/api/family/students/`, `invites/`, `invites/<id>/`, `<resend\|cancel>/`, `students/<id>/overview\|detail\|reports/`, `ask/`, `remove/` | parent; invites 20/h | Parent side: invite by email, dashboards |
| GET/POST | `/api/family/parents/`, `parents/<id>/<accept\|decline\|share\|disconnect>/` | student | Student side: accept invites, control sharing |
| POST, GET/POST | `/api/ops/auth/login/`, `logout/`, `invite/` | public, token-gated | Admin login (password + TOTP) |
| various | `/api/ops/analytics/`, `search/`, `db/…`, `content/…`, `audit/…`, `control/…`, `admins/…`, `settings/…` | `IsAdmin` (some owner-only) | Ops console: DB browser, CMS, audit, flags, jobs |
| GET | `/api/actillion/today` | none (cookie player) | Today's puzzle (**main**) |
| POST | `/api/actillion/plays`, `plays/<id>/rounds/<n>/open\|answer\|timeout` | none; burst and sustained throttles | Play the daily (**main**) |
| GET | `/api/actillion/plays/<id>/results`, `leaderboards` | none | Results, percentile, friends board (**main**) |
| POST | `/api/actillion/invite`, `name`, `friends` | none; throttled | Friends (**main**) |
| GET | `/api/actillion/inviter/<code>`, `/actillion/f/<code>` | none | Invite links (**main**) |

### 2.5 Frontend (`course-ui`)

**Public:**
- `/`, `/sat`, `/act`, `/pricing`, `/parents`, `/about`, `/faq`, `/blog`, `/blog/:slug`, `/contact`, `/terms`, `/privacy`, `/waitlist`, `/maintenance`
- Auth: `/login`, `/signup`, `/forgot-password`, `/reset-password`, `/verify-email`

**Student (`/app/*`):**
- dashboard, onboarding, act-diagnostic, assessments, results
- courses, units, chapters, lessons, cheat sheets
- practice, review, flashcards, games, tutor
- progress, skills, goals, achievements, profile, settings, notifications, search, ace

**Other:**
- Parent (`/parent/*`): dashboard, onboarding, students, reports, settings, notifications
- Ops (`/ops/*`)
- Dev routes: `/dev/design-system`, `/dev/states`, `/dev/game-kit` (**public in production**), and `/dev/course-kit` (DEV builds only)

**`main` routes:**
- `/`: waitlist landing with Hero, Actillion promo, Problem, Solution, Courses, Diagnostics, ProductPreview, Student, Parent, HowItWorks, Waitlist, FAQ, FinalCTA
- `/diagnostics` and `/diagnostics/{math,english,reading,science}`: 10-question mini diagnostics
- `/simulators/balance`
- `/actillion`

**Build health:** `tsc --noEmit` is clean on both branches, and `vite build` succeeds.

| Branch | Main JS chunk (gzip) |
|---|---|
| `main` | 112 KB |
| `course-ui` | 135 KB |

### 2.6 Seeded content

Counted in the local DB (`course-ui` schema) and cross-checked against `backend/learning/content/`.

| Content | Count | Notes |
|---|---|---|
| ACT practice forms | **20** (A01-A20) | `usage=assessment` |
| Sections per form | 3 | English 50q / 35 min, Math 45q / 50 min (**4 choices**, all 900 items), Reading 36q / 40 min. **No Science, no Writing.** |
| ACT form questions | **2,620** | English 1,000, Math 900, Reading 720; 203 passages |
| Scoring tables | **60** (20 forms × 3) | All `is_estimated`: "base curve shifted… recalibrate once real results exist" |
| SAT practice tests | **0** | |
| ACT-DX1 items | **42** | E 10, M1 6, M2E 6, M2H 6, R 8, S 6 (Science optional); about 30 + 6 min |
| SAT-DX1 items | **42** | 7 each across RW1/RW2E/RW2H/M1/M2E/M2H |
| Practice bank (non-form) | 71 | 36 practice + catalog and course items |
| Question kinds | mcq 2,756; spr 11; one each of graph (3), highlight, match, order, spot_mistake, tap_fix | |
| Skills / domains / chapters | **62 / 20 / 62** | 31 ACT, 31 SAT; 41 prerequisite edges |
| Trap codes | 99 | |
| **Items with trap tags** | ACT forms **42 / 2,620 (1.6%)**; diagnostics 84 / 84; bank 5 / 71 | |
| Items with skill + difficulty | 2,775 / 2,775 | `subskill_code` on all form and diagnostic items |
| Lessons | **11** | 7 SAT, 2 ACT (comma splices, read trends), 2 course-kit examples |
| Videos / Mux playback IDs | **0** | |
| Flashcards | 5 decks, 56 cards | |
| Game item banks | 56 items (3 games) | The other 10 games generate items in the browser |
| Achievements | 14 | |
| Actillion (`main`) | 1 fixture puzzle (7 prompts), 12 math generator templates | Days are scheduled by `actillion_generate` in production |
| Test dates | SAT 9, ACT 5 | `learning/content/test_dates.py` |

### 2.7 Checks run

| Check | `main` | `prototype` | `course-ui` |
|---|---|---|---|
| `manage.py check` | no issues | no issues | no issues |
| `makemigrations --check --dry-run` | no changes | no changes | no changes |
| `showmigrations` vs local DB copy | `actillion.0001` unapplied (expected: local DB is `course-ui` schema) | all applied | all applied |
| Backend tests | **98 passed** | not run (contained in `course-ui`) | **169 passed** |
| `tsc --noEmit` / `vite build` | pass / pass | not run | pass / pass |

Playwright suites exist but were not run: `main` `e2e/actillion.spec.ts`; `course-ui` `e2e/act-dx.spec.ts`, `e2e/course-ui.spec.ts`.

---

## 3. Status table

**P0**

### Public site

| Item | Status | Evidence | Notes |
|---|---|---|---|
| Landing page sections | Partial | `main` `frontend/src/App.tsx:37-49`; `course-ui` `frontend/src/pages/Home.tsx:13-22`, `components/home/Sections.tsx` | **Present:** hero, how it works, parents, FAQ, footer on both branches; Actillion promo on `main` only. **Missing:** Kentucky ACT banner, pricing section, teachers/tutors. "Learn by playing" is a small card; "real test practice" is a generic exams block. Testimonials are placeholders (`Sections.tsx:264`). |
| Pages: pricing, parents, teachers/tutors, KY ACT 2027, free ACT diagnostic, FAQ, privacy, terms | Partial | `course-ui` `pages/Pricing.tsx`, `Parents.tsx`, `FAQ.tsx`, `content/legal.ts:1-2`; `main` `/diagnostics/*` | **Missing:** teachers/tutors, Kentucky ACT 2027, a free ACT diagnostic landing page (ACT-DX1 is behind login; `main`'s mini diagnostics are not ACT-DX1). Privacy and terms are drafts "pending legal review". Pricing shows $19 / $29 placeholders, not the spec's plans. |
| Waitlist signup + auto-match to accounts + "founding 100" flag | Done | `main` `backend/waitlist/views.py:16-62`, `notify.py:44,98` | **Dec 18:** A5 (#31): Founding 100 flag, waitlist match and a confirmation email. **Audit, Dec 17:** Signup works, with a team alert. **No confirmation email to the person who signed up.** **No founding flag** (only "spots left" text in the team email). **No matching** of waitlist emails to accounts. |
| Signup source tracking | Done | `frontend/src/lib/attribution.ts:12-24` (both); `main` `lib/source.ts`; `course-ui` `lib/auth.ts:62,73` | **Dec 18:** A1 (#17): first-touch attribution on waitlist and account signup. **Audit, Dec 17:** utm_source/medium/campaign, `?ref`, referrer and content source are captured **only on the page where the form is submitted**. They are held in memory or session storage, so they are lost across page loads. **Not sent on account signup**; no account field stores them. No TikTok series/episode; no utm_content/term. |
| Actillion | Partial | `main` `backend/actillion/`, `frontend/src/actillion/` | **Done:** daily challenge, share text and PNG card, playable without an account. **Leaderboard is friends-only plus a percentile**; no daily public board. Not present on `course-ui`. |
| Claude Design UI implemented | Unclear | `main` `design/actillion/*` only | Actillion designs are committed and built. No app or landing design files are in the repo to compare against. |

### Authentication and user types

| Item | Status | Evidence | Notes |
|---|---|---|---|
| Firebase sign-in; Django verifies ID token on every call | Partial | `course-ui` `backend/accounts/google.py:46-85`, `frontend/src/lib/google.ts`, `accounts/views.py:81` | Google uses a Firebase popup and the token is verified once at login. Email/password is Django-native, not Firebase. Email link is missing. Later calls use a Django session cookie, which differs from the spec (see Questions). |
| Email verification, password reset | Partial | `course-ui` `accounts/models.py:64-91`, `accounts/views.py:250-264`, `components/app/AppShell.tsx:34` | Both flows exist. **Verification is enforced only by the React route guard; no API checks `email_verified`.** |
| Age check (birth month/year); under-13 parent consent | Done | `course-ui` `accounts/models.py:13-38`, `pages/Auth.tsx:348`, `content/legal.ts:16` | **Dec 18:** A2 (#28): birth month/year at signup, under-13s turned away, terms acceptance. #111: `purge_under_13` deletes closed under-13 accounts and their data; Rahbe runs it on production. **Audit, Dec 17:** No birthdate field. Only the text "Under 13? A parent needs to create your account." The privacy draft promises verifiable parental consent that does not exist. The `agree` terms checkbox is not stored. |
| Roles + permission checks on every endpoint | Partial | `course-ui` `accounts/models.py:16-18`, `learning/views.py:14-19`, `ops/models.py:8` | Student and parent only, chosen at signup. Admins are separate `ops.AdminAccount`. **No teacher/tutor or content-editor role.** Every view sets its own permissions, but `IsStudent` admits users with no profile, and there is no `DEFAULT_PERMISSION_CLASSES`. |
| Parent-student linking (6-char code / invite link); teacher join by code/QR; unlink | Partial | `course-ui` `family/views.py:92-127,198,258`, `family/models.py:24` | **Dec 18:** #45: parent linking code and invite link are done. Teacher join is still missing. **Audit, Dec 17:** Parents invite by **email** only (14-day expiry). No code, tokenized invite link or QR. No teacher linking. Unlinking from either side works. |
| Self-serve account deletion | Done | `course-ui` `accounts/views.py:427-446`, `pages/app/Account.tsx:375-380` | **Dec 18:** #45: parents now have a delete-account control too. **Audit, Dec 17:** Students can hard-delete with confirmation. **The parent settings page has no delete control** (the endpoint would work). |

### Onboarding

| Item | Status | Evidence | Notes |
|---|---|---|---|
| Student onboarding | Done | `course-ui` `pages/app/Onboarding.tsx`, `ActDiagnostic.tsx`, `Results.tsx` | **Dec 18:** S1 (#41): test-date presets with the Kentucky state ACT. #114: ACT is pre-selected for launch. **Audit, Dec 17:** **Done:** test choice, goal score, meet Ace, daily minutes, ACT-DX1 resumable by section, results, plan, lands on Home. **Partial:** test date (server list, no presets); grade (asked at signup). **Missing:** birth date, current score, school, student-initiated parent link, ask-a-parent-to-pay. |
| Parent onboarding | Partial | `course-ui` `pages/parent/Onboarding.tsx:31-169`, `parent/Dashboard.tsx` | **Done:** sign up, invite student, dashboard. **Missing:** under-13 consent, choose plan. |
| Teacher/tutor onboarding (code, QR, students list) | Missing | none | Only a waitlist "Educator" role |

### Student app

| Item | Status | Evidence | Notes |
|---|---|---|---|
| Home hub | Partial | `course-ui` `pages/app/Dashboard.tsx:41-200` | **Dec 18:** S2 (#27): daily goal ring and Actillion link. Coins are still missing. **Audit, Dec 17:** **Done:** Ace, today's plan, streak, XP, test countdown. Daily goal is a bar, not a ring. **Missing:** coins, Actillion link. |
| Learn course map with mastery | Done | `course-ui` `pages/app/Learn.tsx:297-325` | Lock, status and level per skill |
| Lessons | Partial | `course-ui` `components/learn/blocks/*`, `sims/index.ts:11-23`, `backend/learning/blocks.py:57-65` | **Done (players):** step-reveal worked examples, cheat sheets, flashcards, trap spotlights, 11 simulators (graph, number line, balance, percent bar, function machine, shape, plus 5 more). Video embeds YouTube, Cloudflare or Mux by ID, captions on. **Missing:** Mux integration (upload, signed playback) and content: 9 real lessons, 0 videos. |
| Knowledge checks | Done | `course-ui` `components/questions/registry.ts:16-18`, `Confidence.tsx`, `backend/learning/graders.py:460` | All 8 kinds plus confidence rating plus mastery check, server-graded. Content is thin: 18 non-MCQ items. |
| Practice bank | Partial | `course-ui` `backend/learning/practice.py:48-416`, `pages/app/Practice.tsx:108-204` | **Done:** skill and difficulty filters, instant feedback, trap explanation. "Never seen" is approximated by "new material". **Missing:** Desmos-able filter, hint ladder. |
| Review queue | Partial | `course-ui` `practice.py:17,157-175`, `Practice.tsx:322-454` | Spaced review until correct twice on different days. **No reason tag on misses.** |
| Games (3 at launch, per-skill results) | In progress | `course-ui` `frontend/src/games/`, `backend/learning/content/games.py:7-32`, `progress.py:471` | **Dec 18:** C5 (#37): rounds report per-skill results to the knowledge model. #114: cards show each game's own skill area. A or B still needs grammar items for most of its 31 mapped skills. **Audit, Dec 17:** 13 playable games. **No per-skill results;** most games are mapped to `sat-linear-equations` and none to ACT skills. "A or B" is algebra, not the grammar series. Scores are client-reported. |
| Ace customization, coins, shop, achievements, streak freezes | Partial | `course-ui` `pages/app/AceCustomize.tsx:10-40`, `backend/learning/obby.py:46` | Ace customization, achievements and streaks are done. Coins exist only in Obby and can't be spent. **No shop, no freezes,** although the landing copy promises freezes (`Sections.tsx:173`). |
| Progress page | Done | `course-ui` `pages/app/Progress.tsx` | **Dec 18:** KM-progress (#60) and W6 (#124): Aptora score from the diagnostic, labelled, beside a "Skill-based estimate" that shows the answers and skills behind it. **Audit, Dec 17:** **Done:** first and latest score, minutes, by unit, tests taken. **Missing:** score-over-time chart, predicted range (the UI says "Not an official or predicted score"). |

### Test runner

| Item | Status | Evidence | Notes |
|---|---|---|---|
| Enhanced ACT full-length runner (E/M/R + optional Science/Writing; composite) | Done | `course-ui` `learning/models.py:476-538` (unused `Attempt.Kind.FULL_LENGTH`, `AttemptSection`); `pages/app/Assessments.tsx:23,36-38` | **Dec 18:** T1 (#29): full-length and section ACT runner. T5 (#69): score report. **Audit, Dec 17:** The 20 forms are loaded with correct section lengths and times, but no endpoint or page runs them. "Full-length" shows "Coming soon". No Science or Writing content. |
| Tools: timer hide, mark, navigator, eliminator, highlighter, line reader, zoom | Partial | `course-ui` `Assessment.tsx:37,54-58`, `ActDiagnostic.tsx:357-402` | **Dec 18:** T2 (#62): extended time, eliminator, highlighter and timer hide on the ACT runner and ACT-DX1. Line reader and zoom are not built. **Audit, Dec 17:** Mark and navigator on both runners; timer hide on SAT only. **Missing:** eliminator, highlighter, line reader, zoom. |
| Desmos (production key, testing build, per-question state) | Done | none | **Dec 18:** T3 (#32, #73): shared Desmos calculator and lesson block; #116 adds it to ACT-DX1 Math. The key comes from `VITE_DESMOS_API_KEY` at build time. **Audit, Dec 17:** No Desmos code on any branch |
| Autosave every answer; resume with time intact | Done | `course-ui` `act_dx.py:248,394`, `views.py:133-173` | **Dec 18:** T1 (#29) autosaves and resumes full-length and section sittings. **Audit, Dec 17:** Done for both diagnostics (server clock, per-answer save). Nothing for full-length tests, because they don't exist. |
| Accommodations: 1.5x/2x time, keyboard-only, screen reader labels | Partial | `course-ui` `Account.tsx:361`, `practice.py` | **Dec 18:** T2 (#62): extended time (1.5x) now covers practice tests and ACT-DX1. No 2x. **Audit, Dec 17:** 1.5x applies to timed practice only, not diagnostics. No 2x. Some keyboard support (SAT A-D and arrows) and many aria labels; no audit. |
| Paper mode | Missing | none | Only printable cheat sheets |
| Score report | Done | `course-ui` `pages/app/Results.tsx:67-305` | **Dec 18:** T5 (#69): scores, timing, skills missed and full review for ACT practice tests. **Audit, Dec 17:** Composite, section scores, missed-item review with explanations (diagnostics). **No per-question time display** (`time_ms` is stored). No full-length report. |

### Diagnostic, knowledge model and plan

| Item | Status | Evidence | Notes |
|---|---|---|---|
| ACT-DX1 → one Aptora score + section scores | Done | `course-ui` `backend/learning/act_dx.py`, `act_diagnostic_scoring.py:22-40` | Composite range plus sections. Scoring constants are marked PROVISIONAL and use A01's estimated table. |
| Every item tagged: skill, section, difficulty, trap type, Desmos-able | Partial | `course-ui` `learning/models.py:235-330`; DB counts in 2.6 | Skill, section and difficulty: 100%. Trap types on **1.6%** of form items. **No Desmos-able field.** |
| Per-skill knowledge model (BKT) fed by diagnostic, practice, lessons, games | Done | `course-ui` `backend/learning/mastery.py:1-206` | **Dec 18:** KM-core (#18) to KM-backfill (#57): BKT per course-map skill, fed by answers and games. #124: a wrong answer never raises knowledge. **Audit, Dec 17:** Rule-based levels 0-3 that never decrease; not BKT. Games don't feed it. |
| Plan engine fills daily minutes | In progress | `course-ui` `backend/learning/services.py:221` | **Dec 18:** KM-plan (#47): plan v1 fills the daily goal from the recommender, behind the `plan_v1` flag. **Audit, Dec 17:** Picks next lesson + one weak skill + diagnostic review. Doesn't fill `daily_minutes` or rank by value. |

### Parents, billing, notifications

| Item | Status | Evidence | Notes |
|---|---|---|---|
| Parent dashboard + weekly Sunday email | Done | `course-ui` `family/data.py`, `family/management/commands/send_digests.py` | **Dec 18:** F8 (#39): scheduled jobs send the digests. **Audit, Dec 17:** Dashboard and digest code done. **No scheduler configured** in `railway.json` / `start.sh`, so emails never send unless cron is set up outside the repo. |
| Plans + Stripe (Checkout, portal, webhooks) | In progress | none | **Dec 18:** B1 (#50): Stripe test mode, Pro through verified webhooks. #55 (checkout and pay link) and #130 (Pro gating) are in review. No live keys. **Audit, Dec 17:** No Stripe code; plan is hardcoded "Free plan" (`frontend/src/lib/student.ts:19`) |
| Ask-a-parent-to-pay link | In progress | none | **Dec 18:** #55 (in review): a parent can pay through a student's pay link without linking first. **Audit, Dec 17:** `familyApi.ask` is a sharing request, not payment |
| Emails | Partial | `course-ui` `accounts/emails.py`, `family/emails.py`, `learning/notify.py:68-81` | **Exist:** verify, reset, parent invite, parent weekly/monthly, test done, streak broken (to parent). **Missing:** welcome, diagnostic results to student, opt-in daily reminder email, streak-at-risk email, receipts, flag fixed, 10pm-7am quiet hours. |

### Teachers and schools

| Item | Status | Evidence | Notes |
|---|---|---|---|
| Teacher referral codes, QR, linked students | Missing | none | `WaitlistSignup.referred_by_code` stores a raw `?ref` and is otherwise unused |

### Internal tools and quality

| Item | Status | Evidence | Notes |
|---|---|---|---|
| Content CMS | Partial | `course-ui` `backend/ops/content.py`, `frontend/src/pages/ops/Content.tsx` | **Dec 18:** #112 and #129: ops publish queue, one unit at a time with a spot-check sample and both solvers' work. **Audit, Dec 17:** **Done:** write, draft, validate, version, restore, publish, archive, bulk edit. **Missing:** review/approval workflow, two-person answer-key check, editing of trap/subskill/tags, content-editor role. |
| Flag-a-question + internal fix queue | Partial | `course-ui` `learning/views.py:381` | **Dec 18:** KM-feedback (#56): weekly item stats with question and lesson flags in the ops console. **Audit, Dec 17:** "Flag" only bookmarks for the student. Reports go only through the contact form topic. |
| Analytics events | Partial | `frontend/src/lib/analytics.ts:1-18` (both); `course-ui` `backend/ops/analytics.py` | **Dec 18:** N1-core (#19): `track()` and `/api/events/` with server-side events. **Audit, Dec 17:** The client tracker is a no-op provider. Only waitlist/diagnostic event names exist. Ops "analytics" is computed from tables. None of the 20 spec events are recorded. |

### Non-functional

| Item | Status | Evidence | Notes |
|---|---|---|---|
| Phones (lessons, games) and Chromebooks 1366x768 (tests) | Done | `course-ui` `e2e/course-ui.spec.ts:17-31`, `e2e/act-dx.spec.ts:281` | **Dec 18:** T8 (#70): Playwright at 1366x768 for the runner and ACT-DX1. Its CI step (#128) waits for Rahbe. **Audit, Dec 17:** e2e runs at 1280x800, 375x812 and 390x844, failing on horizontal scroll. **No 1366x768 test.** |
| Landing under 2s on 4G | Unclear | `main` `scripts/prerender.mjs`; build sizes in 2.5 | Prerendered HTML plus 112 KB gzip JS, but all font subsets ship and there are no preload hints. Not measured. |
| WCAG 2.1 AA; captions on videos | Partial | `course-ui` about 346 `aria-label`, skip link `Home.tsx:29-34`, prefs `index.css:97-108`, captions `blocks/video.tsx:17-19` | **Dec 18:** N2 (#92): axe audit and fixes. #114: darker blue for small text. **Audit, Dec 17:** Good signals; no audit done. Captions default on, but there are no videos yet. |
| Privacy (FERPA/COPPA, no ad trackers, export + deletion) | Partial | `index.html` (no third-party scripts); `course-ui` `accounts/export.py`, `views.py:427` | No trackers; export and deletion exist. COPPA consent missing; legal texts are drafts. |
| Security | Partial | `course-ui` `backend/config/settings.py:37-266` | **Done:** secrets out of repo, DEBUG off by default, CORS limited to `/api`, CSRF set, signup throttled. **Not done:** `NUM_PROXIES=0` default (all users share one throttle bucket behind Railway); no shared cache; no HSTS/SSL redirect/CSP; AI hints have no provider yet. No backup config in the repo. |
| PostgreSQL migration with SQLite waitlist carried over | Partial | `course-ui` `docs/postgres-cutover.md`, `scripts/sqlite_to_postgres.sh`, `backend/ops/management/commands/pg_*` | Tooling is ready and tested on `course-ui`. **Production (`main`) is still on SQLite;** cutover not done. |
| Footer disclaimer (not affiliated with ACT, Inc. / College Board) | Done | `main` `components/Footer.tsx:29`; `course-ui` `components/SiteFooter.tsx:58` | |

**P1 / P2**

| Area | Item | Priority | Status | Evidence | Notes |
|---|---|---|---|---|---|
| Auth | Clever / ClassLink SSO | P2 | Missing | none | |
| Student app | Opt-in school leaderboards | P1 | Missing | `main` commit `05bf1a7` removed Actillion school boards | |
| Test runner | SAT runner (adaptive modules, Bluebook layout, grid-ins, break) + 20 SAT tests + SAT diagnostic | P1 | Partial | `course-ui` `backend/learning/sat_dx.py`, `pages/app/Assessment.tsx:31-385` | SAT-DX1 adaptive runner with grid-ins exists. **0 SAT tests,** no break screen, no full Bluebook layout. |
| Knowledge model | IRT item calibration | P2 | Missing | `course-ui` `act_diagnostic_scoring.py` uses fixed provisional 3PL constants | |
| Notifications | Push notifications (PWA) | P1 | Missing | none | |
| Notifications | Official score report upload + verification | P1 | Missing | none | |
| Teachers and schools | Classes, assignments, results, CSV export, school admin | P2 | Missing | none | |

---

## 4. Problems found (worst first)

1. **The product is split across unmerged branches, and production can't take the app without a database move.**
   - `course-ui` is 16 commits ahead of and 33 behind `main`, with about 15 conflicting files (section 2.2).
   - `course-ui` raises at startup if `DEBUG` is off and `DATABASE_URL` is unset (`backend/config/settings.py:119-150`), so merging means cutting production over to Postgres.
   - Actillion's answer counting relies on SQLite `IMMEDIATE` transactions (`main` `backend/actillion/daily.py:327`). On Postgres it needs `select_for_update` or it can race.
2. **Email verification is not enforced server-side.**
   - Only the React guard checks it (`course-ui` `components/app/AppShell.tsx:34`).
   - An unverified account can call every learning API and accept a parent invite addressed to that email, since invites match the email string only (`family/views.py:233`).
3. **COPPA gap with a public promise.**
   - There is no birthdate or age gate, and the signup "agree" checkbox isn't stored.
   - The privacy draft promises verifiable parental consent (`course-ui` `frontend/src/content/legal.ts:16`).
4. **Throttling is ineffective in production.**
   - `NUM_PROXIES` defaults to 0 (`settings.py:205`), so behind Railway's proxy every user shares one IP bucket. One busy class could lock out signups.
   - There is no `CACHES` setting, so throttle counters are per gunicorn process.
   - Most `/api/learning/*` endpoints have no throttle.
   - Game scores and Obby coins are client-reported (`progress.py:471-480`, `obby.py:46`).
5. **There is no default permission class.**
   - `REST_FRAMEWORK` sets no `DEFAULT_PERMISSION_CLASSES`, so DRF's default is `AllowAny`. A future view that forgets `permission_classes` is public.
   - `IsStudent` passes any user without a profile, including admin accounts (`learning/views.py:14-19`).
6. **Marketing copy promises things that don't exist:**
   - streak freezes, games counting toward mastery, badges (`course-ui` `components/home/Sections.tsx:173-197`)
   - a "7-day free trial" (`pages/Pricing.tsx:68`)
   - placeholder testimonials
   - prices ($19 / $29) that don't match the spec's $25 Pro
7. **Attribution is lost.**
   - UTM and ref values are read only on the submit page and held in memory, so a full page load drops them. `main` routes are separate prerendered documents.
   - `course-ui` never sends attribution with account signup.
8. **Missing indexes and a race on hot tables** (`course-ui` `learning/models.py`):
   - No composite indexes on `Answer` (user, created_at) / (user, question), `GameRound` (user, game), `PracticeSession` (user, mode, started_at), `Attempt` (user, kind, status), or `ParentLink.email`.
   - `act_dx.save_answer` calls `update_or_create` on (user, attempt, question) without a unique constraint (`act_dx.py:248`), so concurrent saves can duplicate rows.
   - `username__iexact` / `email__iexact` lookups (`accounts/views.py:43-45`, `family/views.py:107`) do full scans on Postgres without a functional index.
9. **N+1 and heavy queries:**
   - `mastery.questions_answered` reads `form_passage` per item (`mastery.py:190-206`).
   - The CMS tree loads all 2,700+ questions per call (`ops/content.py:340`); the question view scans all lessons (`ops/content.py:315`); content search lacks `select_related` (`ops/content.py:505-510`).
   - `practice.choose` loads the whole filtered bank into Python (`practice.py:315-331`).
   - Admin `end_sessions` decodes every session row (`ops/auth_views.py:51-59`).
   - Data export runs one query per tutor chat.
10. **Security hardening gaps:**
    - No HSTS, `SECURE_SSL_REDIRECT` or CSP.
    - `client_ip` trusts the first `X-Forwarded-For` value, which can be spoofed in audit logs (`ops/audit.py:20-21`).
    - Admin TOTP secrets are stored in plaintext, and codes can be replayed within their window (`ops/models.py:8`, `ops/totp.py`).
11. **No CI.** No `.github/workflows` on any branch; the 267 backend tests and the Playwright suites only run by hand.
12. **Scheduled jobs are not scheduled.** `send_digests` (parent weekly, streak alerts) and `actillion_nightly` / `actillion_generate` have no cron in `railway.json` or `start.sh`. Actillion falls back to an all-template Math day if nobody runs the generator (`main` `daily.py:87-127`).
13. **Dev pages ship to production.** `/dev/game-kit`, `/dev/design-system` and `/dev/states` are ungated (`course-ui` `App.tsx:143-145`), and `robots.txt` allows all.
14. **Some frontend calls bypass `VITE_API_BASE_URL`:** `/api/status/` (`AppShell.tsx:88`, `Maintenance.tsx:16`), `/api/auth/export/` (`lib/account.ts:17`) and ops CSV (`lib/ops.ts:96,111`). They break if the API ever moves to its own host.
15. **SEO regression on `course-ui`.** The prerender only swaps `<title>`, so canonical, og:url and description are the homepage's on every page (`scripts/prerender.mjs:9-16`). `main` does this per page.
16. **Scores are provisional.** All 60 ACT scoring tables are estimates, and ACT-DX1 maps every section through A01's table with PROVISIONAL constants. That is fine for now, but they need equating before score claims are marketed.
17. **Small bugs and dead code:**
    - `int(p.get("page"))` without a guard can 500 (`ops/admin_views.py:201`).
    - `Passage` `CheckConstraint(check=…)` is deprecated and will be removed in Django 6 (`learning/models.py:221`).
    - Dead code: unused `AttemptSection` and the full-length/section enums, the tutor stub, the retired `catalog.DIAGNOSTIC` items (still upserted), and `referred_by_code`.
    - The demo-account password is hardcoded in `seed_demo_students.py:10` and `frontend/e2e/helpers.ts:5`. Both are DEBUG/e2e only.
18. **No committed secrets found.**
    - Hits were a DEBUG-only fallback `SECRET_KEY` (`settings.py:18` on `main`, `:43` on `course-ui`), a build-only key in `Dockerfile:30`, and test-fixture passwords in test files.
    - No `.env` was ever committed.
    - The untracked `.dev-test-accounts.txt` (local test logins) is **not gitignored on `main`** and could be committed by accident there (`course-ui` has ignored it since edf1dd5; after F1 it is ignored everywhere).
19. **Local working copy notes (not repo problems):**
    - Local `main` is 23 commits behind `origin/main`. I didn't pull.
    - During today's "run locally" step, before this audit was requested, I ran `migrate` from `main`, which applied `waitlist.0002_source_content` to the local `backend/db.sqlite3` (a `course-ui`-schema DB). `course-ui` doesn't know those two columns, so a waitlist insert from `course-ui` against this local DB could fail on NOT NULL. This is local only.
    - The same step left an uncommitted one-line change in `frontend/vite.config.ts` (`API_PROXY` override).

---

## 5. Build plan

Sizes: S = under a day, M = 1 to 3 days, L = more than 3 days.

`IDs` are referenced in "Depends on".

### Phase 0: one deployable base

| ID | Task | Size | Touches | Depends on |
|---|---|---|---|---|
| F1 | Merge `main` into `course-ui`: port Actillion, mini diagnostics and the balance sim into react-router and the prerender (with per-page meta), re-point imports to `components/waitlist/*`, keep the verification meta tag, resolve settings/urls/requirements. Decide what `/` shows (Questions 3). | L | `backend/config/*`, `backend/actillion/`, `frontend/src/{App,routes,main,entry-server}.tsx`, `scripts/prerender.mjs`, `index.css` | none |
| F2 | Merge `claude/import-signups-csv` | S | `backend/waitlist/admin.py`, `importer.py`, tests | F1 |
| F3 | CI: GitHub Actions running Django tests on Postgres, `tsc`, `vite build`, and the Playwright smoke test | S | `.github/workflows/` | F1 |
| F4 | Production settings hardening: `DEFAULT_PERMISSION_CLASSES=IsAuthenticated`, default throttles, `NUM_PROXIES=1` on Railway, shared cache (Postgres or Redis), HSTS + SSL redirect + basic CSP, X-Forwarded-For handling, gate `/dev/*` | M | `backend/config/settings.py`, `ops/audit.py`, `frontend/src/App.tsx` | F1 |
| F5 | Enforce email verification server-side (permission on student, parent and family-accept views) | S | `accounts/`, `learning/views.py`, `family/views.py` | F1 |
| F6 | Indexes: composite on `Answer`, `GameRound`, `PracticeSession`, `Attempt`; `ParentLink.email`; functional lower(email) indexes. Unique (user, attempt, question) for diagnostic answers. Fix the `IsStudent` no-profile hole. | S | `learning/models.py`, `family/models.py`, migrations | F1 |
| F7 | Postgres cutover (staging rehearsal, then prod): Railway Postgres, `pg_preflight` → dump/load (waitlist incl. source fields + Actillion) → `pg_verify_cutover` → switch. Fix the Actillion counter race with `select_for_update`. Daily backups and a restore drill. | M | `scripts/sqlite_to_postgres.sh`, `actillion/daily.py`, Railway config | F1, F2, F6 |
| F8 | Scheduler: Railway cron for `send_digests`, `actillion_nightly`, `actillion_generate` | S | `railway.json` / cron service | F7 |

### Phase 1: identity, roles, attribution

| ID | Task | Size | Touches | Depends on |
|---|---|---|---|---|
| A1 | First-touch attribution: store utm_* (+content/term), `ref`, TikTok `series`/`ep` and landing page in a first-party cookie on first visit; send on waitlist and account signup; `SignupSource` fields on Profile | M | `frontend/src/lib/attribution.ts`, `accounts/models.py`, `serializers.py`, `waitlist/` | F1 |
| A2 | Birth month/year at signup + age gate; under-13 flow (parent creates/approves, consent record with timestamp) or block (Questions 8); store terms acceptance | L | `accounts/`, `pages/Auth.tsx`, `family/`, legal copy | F5 |
| A3 | Roles: add teacher/tutor and content editor; role at first sign-in; permission classes per role; map ops admins to content-editor permissions | M | `accounts/models.py`, permission classes in all apps, `ops/core.py` | F4 |
| A4 | Linking codes: 6-character parent code + tokenized invite link (keep email invite); teacher/tutor code + QR; student joins by code; unlink both sides | M | `family/`, new `teaching` app or `family` extension, `qrcode` already in deps | A3 |
| A5 | Waitlist → account matching at signup; `founding_100` flag (first 100 by `created_at`, frozen); waitlist confirmation email | M | `waitlist/`, `accounts/views.py`, email templates | A1, F7 |
| A6 | Parent self-delete UI; optional email-link sign-in (Questions 1) | S | `pages/parent/Settings.tsx`, `accounts/` | F5 |

### Phase 2: content model, knowledge, plan

| ID | Task | Size | Touches | Depends on |
|---|---|---|---|---|
| C1 | Tagging schema: `desmos_able` bool, trap types per distractor (`distractors`) editable in the CMS, subskill/tags editable | M | `learning/models.py`, `ops/content.py`, `pages/ops/Content.tsx` | F1 |
| C2 | CMS workflow: draft → review → approve → publish → retire; content-editor role; **two-person answer-key check** (a second editor must confirm the key before publish) | L | `ops/models.py`, `ops/content.py`, ops UI | A3, C1 |
| C3 | Tag the 2,620 ACT form items: trap types and Desmos-able. Content work, tool-assisted. | L | `learning/content/act/*`, CMS | C1 |
| C4 | Flag-a-question button (all players) → internal fix queue in ops → "flag fixed" email | M | `learning/`, `ops/`, question players | C2 |
| C5 | Games report per-skill results (`GameRound` → per-skill `Answer` or `skill_results` JSON); map games to ACT skills; choose the 3 launch games (Questions 6), retheme "A or B" to grammar if intended | M | `frontend/src/games/*`, `learning/progress.py`, `content/games.py` | F1 |
| C6 | BKT knowledge model per skill (`SkillKnowledge` p(known), fit from Answer stream: diagnostic, practice, lesson checks, games); keep rule-based levels for display | L | `learning/mastery.py` (+ new module), `Answer` source enum | C3, C5 |
| C7 | Plan engine: fill `daily_minutes` with highest value-per-minute skills (gap to goal × p(not known) × exam weight) + due review items | M | `learning/services.py` | C6 |
| C8 | Hint ladder (2-3 authored hints per item, then the trap explanation); wire the AI tutor provider with per-user rate limits | M | `learning/models.py`, `tutor.py`, `PracticeSession.tsx` | C1, F4 |
| C9 | Mux integration: direct upload from the CMS, signed playback, captions track; ACT lesson content (enough to cover the 31 ACT skills) | L | `learning/blocks.py`, `ops/content.py`, `blocks/video.tsx`, content | C2 |

### Phase 3: Enhanced ACT test runner

| ID | Task | Size | Touches | Depends on |
|---|---|---|---|---|
| T1 | Full-length and per-section runner on the 20 forms: start/serve/autosave/resume with a server clock per section (reuse ACT-DX1 patterns), `AttemptSection` raw → scale via `ScoreTable`, composite = round(avg(E, M, R)) | L | `learning/` (new `act_runner.py`, views, urls), new `pages/app/ActTest.tsx` | F6 |
| T2 | Runner tools: timer hide, answer eliminator, highlighter (passages), line reader, zoom; shared with ACT-DX1 | M | runner components | T1 |
| T3 | Desmos: production API key in env, calculator configured like the official testing build (notes, folders, images off), graph state saved per question with the attempt | M | runner, `Attempt` / `Answer.response` | T1, Questions 9 |
| T4 | Accommodations: 1.5x / 2x applied to diagnostics and tests from the profile, keyboard-only pass, screen-reader labels audit of the runner | M | runner, `act_dx.py`, `StudyProfile` | T1 |
| T5 | Score report: per-question time, skills missed, full review with explanations; feeds C6 | M | `Results.tsx`, results endpoint | T1 |
| T6 | Paper mode: printable form + bubble sheet (print CSS / PDF) and a fast answer-entry screen that grades into an attempt | M | new pages, `learning/` | T1 |
| T7 | Optional Science (40q/40m) and Writing: content source (Questions 5) + runner support | L | content, runner | T1 |
| T8 | 1366x768 Chromebook Playwright project for the runner and diagnostic | S | `playwright.config.ts`, e2e | T1 |

### Phase 4: student app gaps

| ID | Task | Size | Touches | Depends on |
|---|---|---|---|---|
| S1 | Onboarding: birth date (from A2), current score, school (optional), test date presets ("not booked", "school day March 2027") | S | `Onboarding.tsx`, `StudyProfile` | A2 |
| S2 | Home hub: goal ring, coins, Actillion link | S | `Dashboard.tsx` | F1 |
| S3 | Coins economy (earn rules server-side), cosmetic shop for Ace, streak freezes | M | `learning/` (new models), `AceCustomize.tsx`, new Shop page | S2 |
| S4 | Progress: Aptora score over time, predicted range from C6 | M | `Progress.tsx`, `progress.py` | C6, T5 |
| S5 | Review queue reason tags (careless / concept / trap / time) | S | `ReviewItem`, review UI | F1 |
| S6 | Practice filters: true "never seen", Desmos-able | S | `practice.py`, `Practice.tsx` | C1 |

### Phase 5: billing and notifications

| ID | Task | Size | Touches | Depends on |
|---|---|---|---|---|
| B1 | Stripe: products/prices (Free, Pro $25/mo with price lock, test-date pass one-time, founding-100 free for life, need-based counselor code), Checkout, customer portal, webhooks → `Subscription`/`Entitlement` in Django, server-side gating | L | new `billing` app, `requirements.txt`, settings, Pricing and Account pages | A5, F7 |
| B2 | Ask-a-parent-to-pay: student generates a link, parent pays via Checkout, plan applies to the student | M | `billing`, `family` | B1, A4 |
| B3 | Parent "choose plan" in onboarding/settings; pricing page and landing pricing section aligned to B1 | S | `pages/Pricing.tsx`, parent pages | B1 |
| B4 | Emails: welcome, diagnostic results, opt-in daily reminder, streak at risk, receipts (Stripe), flag fixed; quiet hours 22:00-07:00 in the user's timezone | M | `accounts/emails.py`, `learning/notify.py`, `family/management/*` | F8, B1 |

### Phase 6: public site

| ID | Task | Size | Touches | Depends on |
|---|---|---|---|---|
| P1 | Landing: Kentucky ACT banner, learn-by-playing, real test practice, Actillion, pricing, teachers/tutors sections; remove false claims and placeholder testimonials | M | `pages/Home.tsx`, `components/home/*` | F1, B3 |
| P2 | Pages: teachers/tutors, Kentucky ACT 2027, free ACT diagnostic landing (signup → ACT-DX1) | M | new pages, routes, prerender list | F1 |
| P3 | Actillion daily public leaderboard (top N by score, then time; first-name only) | M | `actillion/daily.py`, views, UI | F7 |
| P4 | Legal review of privacy/terms (COPPA, FERPA), contact address | S | `content/legal.ts` | A2 |

### Phase 7: analytics and launch quality

| ID | Task | Size | Touches | Depends on |
|---|---|---|---|---|
| N1 | Event tracking: `Event` table + endpoint (or a privacy-friendly provider, Questions 10); all 20 spec events with user id, role and signup source; server-side for trusted events (checkout, test_complete) | M | `frontend/src/lib/analytics.ts`, new `analytics` app, emit points | A1, A3 |
| N2 | WCAG 2.1 AA audit and fixes (axe in CI + manual screen-reader pass) | M | frontend-wide | T2 |
| N3 | Performance: 4G Lighthouse budget in CI, latin-only font subsets, preload hero assets | S | `index.css`, `index.html`, CI | F3 |
| N4 | Fix the problems not covered above: `VITE_API_BASE_URL` bypasses, admin page int 500, Django 6 `check=` deprecation, TOTP replay/encryption, `end_sessions` scan, N+1s from problem 9 | M | various | F1 |

### P1 (summer 2027)

| Task | Size | Depends on |
|---|---|---|
| SAT full runner (Bluebook layout, 2 adaptive modules per section, grid-ins, 10-minute break) built on T1-T5 | L | T1-T5 |
| Author/load 20 SAT tests and an SAT-DX in the same structure as the ACT forms | L | C2 |
| Opt-in school leaderboards (Actillion and app) | M | A4 |
| PWA push notifications with quiet hours | M | B4 |
| Official score report upload + verification (manual review queue in ops) | M | C2 |
| Remaining games (6 of 9 beyond the launch 3) with per-skill reporting | M | C5 |

### P2 (schools and scale)

| Task | Size | Depends on |
|---|---|---|
| School admin role; classes, assignments, class results, CSV export | L | A3, A4 |
| Clever / ClassLink SSO | L | A3 |
| IRT calibration from response data; re-equate scoring tables | L | C6, enough response volume |

---

## 6. First 10 tasks

| # | Task | Acceptance test |
|---|---|---|
| 1 | **F1** Merge `main` into `course-ui` on a new branch | All 267 backend tests and `tsc`/`vite build` pass, and `/`, `/actillion`, `/diagnostics/math` and `/app/dashboard` all load in a production build. |
| 2 | **F2** Merge the import-signups-csv branch | Exporting the waitlist to CSV and importing it into an empty DB reproduces every row with the original `created_at`. |
| 3 | **F3** GitHub Actions CI | A pull request shows a green check that ran the Django tests on Postgres, `tsc`, and `vite build`. |
| 4 | **F4** Production settings hardening | A test view with no `permission_classes` returns 403 anonymously, two clients behind one proxy get separate throttle buckets, and a non-DEBUG response carries HSTS. |
| 5 | **F5** Server-side email verification | An unverified student gets 403 from `/api/learning/summary/` and from accepting a parent invite; after verifying, both succeed. |
| 6 | **F6** Indexes, answer uniqueness, `IsStudent` fix | Two concurrent `PUT …/answer/` calls for the same question leave exactly one `Answer` row, and a profile-less admin gets 403 on `/api/learning/summary/`. |
| 7 | **F7** Postgres cutover (staging, then prod) | `pg_verify_cutover` reports matching row counts for waitlist and Actillion, the live site reads from Postgres, and a backup restore drill succeeds. |
| 8 | **F8** Scheduled jobs | On staging, a Sunday-run digest sends one parent email (deduped on rerun) and `actillion_generate` keeps 21 days scheduled. |
| 9 | **A1** First-touch attribution | Landing on `/?utm_source=tiktok&series=beat-ace&ep=4`, browsing two pages and signing up stores all those values on the new account and the waitlist row. |
| 10 | **A2** Birthdate, age gate, parental consent | A 12-year-old cannot reach `/app/*` until a parent's consent is recorded (with timestamp), while a 16-year-old goes straight to onboarding with terms acceptance stored. |

---

## 7. Questions for you

1. **Auth model.** The spec says Firebase for all sign-in, with Django verifying the Firebase ID token on every API call. The code uses Django sessions for everything and Firebase only for the Google popup. I recommend keeping sessions: they're built, tested and CSRF-protected. Is it OK to keep them and add Firebase email-link only if you want it?
2. **Base branch.** May I treat `course-ui` as the app's base (it contains `prototype`) and, after the merge, delete `prototype` and the merged `claude/*` branches?
3. **Homepage at merge.** Keep `main`'s waitlist landing (Actillion promo, mini diagnostics) as `/` until launch, or switch to `course-ui`'s app homepage now?
4. **Pricing.** The spec has Free / Pro $25/mo / test-date pass / founding 100. The code shows Premium $19 and Family $29. Is the Family plan dropped, and what does the test-date pass cost?
5. **Science and Writing.** The 20 ACT forms have no Science, and ACT-DX1 has only 6 Science items. Is there a content source for optional Science (40q) and Writing, and are they needed by March 2027?
6. **Launch games.** Which 3 games launch, and should "A or B" be the grammar format from the video series rather than the current algebra version?
7. **Parent linking.** Replace the email invite with codes and links, or keep all three?
8. **Under 13.** Kentucky's state ACT is taken in 11th grade. Can we simply block under-13 signups at launch (much less COPPA work), or must under-13 students be supported with parental consent?
9. **Desmos.** Do you have, or have you applied for, a production Desmos API key and partnership?
10. **Analytics.** Which tool: our own events table, self-hosted PostHog, or PostHog Cloud with no ad features? It must stay tracker-free in the app.
11. **"Aptora score".** Is it the ACT 1-36 composite, or its own scale shared across ACT and SAT?
12. **AI tutor.** Is the Ace tutor P0? If so, which provider (the Actillion generator already uses Claude), and what per-student daily limit?
13. **Designs.** Only the Actillion designs are in the repo. Where are the Claude Design files for the app and landing, so I can check the implementation against them?
14. **Hosting.** Railway Postgres for production, or another provider? This also decides how backups are done.

---

## 8. Launch execution (from docs/LAUNCH_PLAN.md)

Decisions in `docs/LAUNCH_PLAN.md` section 2 answer the questions in section 7 above and supersede them. Post-launch items listed there are out of scope until Jan 15.

### Launch progress (updated by the orchestrator)

Merged into `course-ui`: #11-#16 (Phase 0), #21 P1, #23 F4, #24 log, #22 L5-manifest, #17 A1, #19 N1-core, #20 K0, #27 S2. Full per-merge log: `docs/LAUNCH_PLAN.md` §10. Overnight run: `docs/overnight-report.md`.

Overnight Dec 18 (00:50 to 06:00 ET): 66 more PRs merged, among them F6, F7, F8, T1, T3, T5, the Desmos block, A2, A5, P1b to P1d, S1, C5, Boss Level, N2, the whole knowledge model (KM-core to KM-progress), the course-map draft loader, the trap-code validator and 216 draft lessons (211 load; 5 ACT Science drafts stay unloaded) (ACT English, Math and Reading, BOTH English, Math and Reading, strategy and Test Week). Still open (as of 06:00 ET Dec 18; see the day-run summary below): billing (#45, #50, #55), A3 (#80), T2 (#62), T8 (#70), N3 (#99), P2 specs (#86, #96, #107). See `docs/overnight-report.md`.

### Day run, Dec 18: morning snapshot (lane queues after Rahbe's decisions)

| Lane | Now | Then |
|---|---|---|
| 1 | F7d: startup order, cutover-runbook steps for the profile check and `knowledge_backfill`, `SITE_URL` on staging, configurable dev proxy | Command to delete deactivated under-13 accounts and their data (dry run by default; Rahbe runs it on production); CI and test hardening |
| 2 | #62 T2 CI fix | #70 T8 (keep); calculator in the ACT diagnostic; ACT diagnostic and runner time counted toward the daily goal |
| 3 | #80 A3 CI fix | Billing round 5 (#45, #50, #55); parent pays by pay link without linking, and unlinking doesn't cancel; draft Free and Pro terms in `legal.ts` |
| 4 | P1e: darker blue for small text, `/app` redirect, 404 inside the app, game-card skill labels, ACT pre-selected, Science copy audit | Fix #96's review findings if Lane 5 is busy |
| 5 | L5-solve-1: two-solver work for U90, U99, the U00 strategy units and the Desmos Playbook | Fix #96 (made-up-study notes, stock stems); next units in queue order; #86 and #107 reviews; 167 priority 2 Math specs |
| 6 | OPS-publish: publish queue (one unit at a time, 10% spot-check, both solvers' work, publish unit) and the fix for lessons locked behind unpublished prerequisites | Recommender ranks Science last when skipped; predictor and the two scores on Progress; #101 from warning to error |

Parked until after Jan 15: #99, #93, #103, #106.

Day run, Dec 18 (08:00 ET on): 28 more PRs merged, among them T2 test tools, A3, B1 Stripe test mode, parent linking (#45), the under-13 purge command, the publish queue, two-solver work for all 2,079 non-Science questions, T8 Chromebook specs, and the walkthrough fixes for findings 3 to 9. Per-merge lines are in `docs/LAUNCH_PLAN.md` §10.

### Waiting for Rahbe

- Run the under-13 purge (`purge_under_13`, #111) on production after reviewing its dry run.
- Stripe test keys.
- Legal review of the terms, the refund policy and tax; bump `TERMS_VERSION` when they're published.
- Merge the PRs that touch `.github/workflows/` (the lanes' token can't): #118, #128 and #133 (#133 after #132, which has merged), plus the older #59, #67, #71 and #95.
- CI timeout headroom: the backend job runs close to its 20-minute limit (`learning.tests_lesson_status` alone takes about 2.5 minutes), and raising `timeout-minutes` is a workflow change.
- `STRIPE_LIVE_OK=1` is unset. Until Rahbe sets it at launch, only Stripe test keys work and live-mode webhook events are refused (#50).
- Decide which course units are Pro-only, or whether Pro covers only full practice tests at launch.
- Refund consistency: decide whether cancellations caused by closing or deleting an account refund the current period.
- Ops note: suspending a student leaves their parent's Pro billing running.
- Whether to clear the `~/.npm` cache (645 MB) to free disk on the build machine.

### Conventions (Dec 18)

- The lanes' GitHub token can't merge PRs that touch `.github/workflows/`. Those PRs are titled "[needs Rahbe]" and Rahbe merges them.
- Solutions files: a disagreement a reviewer has settled keeps `agree: false` and adds `resolved: {by, note}` with a non-empty note (`solutions_check.py` refuses it on agreed entries).
- The shared throwaway test Postgres runs with `max_wal_size=64MB` to keep its WAL small on the nearly full disk.
- Content rulings: generic, unnamed math word problems don't need the made-up note; named invented places, people or studies told as fact do. "Which choice best accomplishes this goal?" is allowed as a generic stem frame.
- Pro gating stays off while billing is unavailable.
- The under-13 purge leaves audit records as they are (Rahbe).

### Cross-lane requests

Lanes add one line here when they need a change in files another lane owns: `date | from lane | to lane | request | status`.

| Date | From | To | Request | Status |
|---|---|---|---|---|
| 2026-12-17 | Lane 0 (F1) | Lane 3 | `backend/waitlist/notify.py` posts to Resend directly and skips the ops email kill switch (`ops.mail.SwitchableBackend`): send through Django's mail backend. | Done in A5 PR (`deliver` now uses `send_mail`) |
| 2026-12-17 | Lane 0 (F1 review) | Lane 4 | Canonical URLs lost main's trailing slash (`/actillion/`, `/diagnostics/math/` now canonicalize without it; both still 200). Pick one form and 301 the other in `spa_page`. | Decided by Lane 4 (P1): canonicals use the no-slash form (`/actillion`, `/diagnostics/math`; `/` stays `/`), matching the router, the prerendered `_pages/<route>.html` files and every `paths.*` link. The 301 is routed to Lane 1 in the next row. |
| 2026-12-18 | Lane 4 (P1) | Lane 1 | Trailing slash: in `backend/config/urls.py` `spa_page`, 301 any non-root path ending in `/` to the same path without it, keeping the query string (UTM and `ref` values must survive). Collapse leading slashes so `//evil.com/` can't become an open redirect. Exact change, at the top of `spa_page`: `if request.path != "/" and request.path.endswith("/"):` / `target = "/" + request.path.strip("/")` / `qs = request.META.get("QUERY_STRING", "")` / `return HttpResponsePermanentRedirect(f"{target}?{qs}" if qs else target)` (import `HttpResponsePermanentRedirect` from `django.http`). Test: `/actillion/` and `/diagnostics/math/?utm_source=x` 301 to `/actillion` and `/diagnostics/math?utm_source=x`; `/`, `/actillion` and `/actillion/f/<code>/` (matched earlier) are unchanged; `//evil.com/` redirects to `/evil.com`. Also change `backend/actillion/views.py:203` to redirect to `/actillion` (not `/actillion/`), so invite links don't take two hops. | Done by Lane 1 (`[Lane 1] Trailing-slash 301`). Also re-encodes the path, so `/%5Cevil.com/` and `/%09/evil/` can't redirect off-site. |
| 2026-12-18 | Lane 4 (P1) | Lane 0 (route to the owner of the diagnostics and simulator pages) | Internal links still use the slash form and will cost a redirect hop once the 301 above lands: `frontend/src/components/diagnostic/DiagnosticCards.tsx:44` (`/diagnostics/${slug}/`) and `:115` (`/simulators/balance/`), `components/diagnostic/DiagnosticPage.tsx:46` and `:471`, `components/sims/BalancePage.tsx:40` (`/diagnostics/`). Use `paths.diagnostics`, `paths.diagnostic(slug)` and `paths.balanceSim`. | Done in P1b (Lane 4 now owns these files) |
| 2026-12-18 | Lane 4 (P1) | Lane 0 (route to the owner of the public pages; none is assigned in LAUNCH_PLAN §4) | False claims on public pages outside Lane 4's files, checked against the code on `course-ui` a86cdc5. `frontend/src/content/faq.ts` (used by `/faq` and `/parents`): line 7 plan is "paced to finish before your test date" (the plan never reads `test_date`, `learning/services.py:221-246`); line 9 shared skills carry mastery across exams (no cross-exam mastery code); line 10 an ACT Writing course (none exists); line 11 free plan limits "first unit of every course, 20 practice questions a day" (no gating exists); line 12 7-day Premium trial (no trial at launch); line 13 under-13 can sign up via a parent (A2 blocks under 13); line 15 and 36 tutor conversations (the AI tutor is a stub, post-launch); line 19 "similar new questions are added to your plan" (not built); lines 20-21 and 30 cancel/refund/Premium flow (no billing; plans are Free and Pro); lines 37-38 Premium and Family plan (no Family plan). Line 26 shared-skill mastery again. `frontend/src/pages/Parents.tsx`: lines 166-179 Family plan block ($29, "Premium for up to 3 students"): remove it, then delete the deprecated `prices` export in `pages/Pricing.tsx` (Lane 4 kept it only so Parents.tsx compiles); line 112 "Ace tutor conversations". `frontend/src/pages/About.tsx:48` "the voice of the AI tutor ... nudges you when your streak is at risk ... walks you through mistakes one hint at a time" (no AI tutor, no streak-at-risk nudge); `:10` "Every practice question links to the lesson that teaches it ... names the misconception behind the wrong choice" (ACT form items have one explanation, not per-choice). `frontend/src/content/exams.ts` (`/sat`, `/act`): lesson counts 100 and 188 and question counts 2,800+ and 3,400+ (9 lessons exist), "Science passages ... Timed section tests for all four sections, and full-length practice exams" (no runner yet; Science is post-launch), lines 37/62 shared skills count toward both exams, line 38 SAT full-length tests (none exist). `frontend/src/pages/Exam.tsx:124` "retake section tests" (no section tests yet). | Done in P1b (Lane 4 now owns these files) |
| 2026-12-18 | Lane 4 (P1) | Lane 3 | `frontend/src/content/legal.ts:7` (terms draft): "Premium and Family plans renew automatically". Launch plans are Free and Pro; there is no Family plan. Update with B1. | Done in A2 (#28): the line is gone; billing terms come with B1 |
| 2026-12-18 | Lane 4 (P1b) | Lane 0 (owner of the app pages) | App copy that names practice tests before the T1 runner exists: `frontend/src/lib/family.ts:8` share label "Practice test results" (today it only holds diagnostics), `pages/app/Results.tsx:142` "Take practice tests to see your progress here", `pages/parent/Settings.tsx:219` "Practice test completed", `pages/parent/Student.tsx:77,90` "practice test results" / "No practice tests yet", `pages/parent/Dashboard.tsx:192,196` "practice test results" / "No practice test yet". (The Assessments, Learn and progress "section test" claims went to Lane 2 with T1.) These become true when T1 merges; recheck at code freeze and relabel to "Diagnostic and test results" if T1 slips. | Open |
| 2026-12-17 | Lane 0 (F1 review) | Rahbe / deploy | Confirm `SITE_URL` is set in Railway: the merged default is the apex `https://aptoraprep.com` (main's was `www`). | Open |
| 2026-12-17 | Lane 5 | Lane 2 | K0 `import_course_map`: read `content/course-map/course-map.csv` (271 skills, 51 units) and `prerequisites.csv` (214 edges, `hard`/`soft`). `Skill.code` = `skill_id`, `Skill.test` = `test` (`ACT`, `SAT` or `BOTH`). A `BOTH` skill belongs to both courses: `BOTH-ENG`/`BOTH-READ` go in the SAT Reading and Writing course, `BOTH-MATH` in the SAT Math course. Units need `unit_id`, `unit_title` and an order. `U00` is each section's strategy unit and opens the section; `BOTH-MATH-U00` (Desmos Playbook) opens Math in both courses. Upsert on `skill_id`; never key on title or slug. | Done in the K0 PR |
| 2026-12-17 | Lane 5 | Lane 2 | K0 whole-test units: the ID pattern has no whole-test section, so ACT Strategy is `ACT-ENG-U90`, ACT Test Week `ACT-ENG-U99`, SAT Strategy `SAT-RW-U90`, SAT Test Week `SAT-RW-U99`. Place U90 first and U99 last in the course, whatever its section. U90/U99 skills carry section `ENG`/`RW` but must not count toward English or RW mastery. IDs approved by Rahbe 2026-12-17. | Done in the K0 PR |
| 2026-12-17 | Lane 5 | Lane 2 | K0 `apply_skill_crosswalk`: `skill-crosswalk.csv` maps exactly the 62 old skills (`old_skill_slug`). The 95 question `subskill_code` values are in a separate `subskill-crosswalk.csv` (`subskill_code, new_skill_id, notes`). 31 old skills are umbrellas that split across several new skills, so retagging questions by old skill alone is lossy. Retag questions from the per-question `question-skill-map.csv` (2,761 questions: `question_slug`, `skill_id`, `secondary_skill_ids`; skip the 14 `source=example` DEBUG rows), and use `skill-crosswalk.csv` for answers/attempts and as a fallback. | Done in the K0 PR |
| 2026-12-17 | Lane 5 | Lane 2 | K0 `Question.secondary_skills`: fill from `secondary_skill_ids` in `question-skill-map.csv` (`;`-separated). Today this holds the ACT Modeling skill for the 163 `MOD`-tagged questions. | Done in the K0 PR |
| 2026-12-18 | Lane 2 (K0) | Lane 1 | The Docker image has no `content/` folder (`Dockerfile` copies only `backend/`), so the K0 importers can't run on Railway. Add `COPY content/ content/`. Then run the importers so a failure can never stop production booting under `set -e`: either a separate release step, or in `deploy/start.sh` after the loaders with each one guarded, e.g. `python manage.py import_course_map \|\| echo "import_course_map failed"`, the same for `apply_skill_crosswalk`, and `[ -f ../content/videos/manifest.csv ] && python manage.py import_video_manifest \|\| echo "import_video_manifest failed"`. All three are idempotent and write nothing on bad input. Running them on production needs Rahbe's yes. | Open |
| 2026-12-18 | Lane 2 (K0) | Ops console owner | FYI, done in the K0 PR: `ops/content.py` `SkillsListView` now lists only units and skills that have an app course (`section`), because course-map units have none and the picker read `d.section.exam`. Two filter lines, no behavior change for existing content. | Done in the K0 PR |
| 2026-12-18 | Lane 2 (K0) | Lane 5 | Lesson video steps point at the manifest: `{"kind": "video", "provider": "mux", "video_id": "<manifest video_id>", "minutes": n}`. The lesson shows "coming soon" until the manifest row has a `mux_playback_id`. A manifest ID with any other provider fails validation. Note: `load_content` still resolves lesson `skills` against the legacy catalog slugs, so lesson files can't list course-map skill IDs yet (K0 follow-up). | Open |
| 2026-12-18 | Lane 2 (T1) | Lane 6, Lane 1 | FYI, done in the T1 PR: `learning/hooks.py` calls `knowledge.services.apply_attempt(attempt)` and `analytics.track(...)` after commit, only when the app is installed (`apps.is_installed` + lazy import; failures log the exception type only). Called from `services.grade()` (SAT diagnostic, so also `sat_dx.submit_module`), `act_dx.finish` (`diagnostic_complete`), the ACT form runner `act_runner.finish` (`test_complete`, props exam/form/kind/composite/sections) and `courses.complete_lesson` (`lesson_complete`, first completion only). Sitting answers are graded with queryset `.update()`, so no Answer save signals fire. | Done |
| 2026-12-17 | Lane 6 (KM-core) | Lane 2 | K0 fields the knowledge model reads (full list in `docs/knowledge-model.md` section 5): `learning_skill.code` (course-map `skill_id`, unique), `learning_skill.test` (`ACT`/`SAT`/`BOTH`), the course-map `section` and `unit_id` per skill (on the skill or a unit row with a `code`; needed to exclude U90/U99), a prerequisite through table (`skill_id`, `prerequisite_id`, `strength` `hard`/`soft`), `Question.secondary_skills` (M2M, 0-2), `Question.desmos_able`, `Question.est_seconds`, `Question.test_format`, trap codes kept in `Question.distractors` (`{"<choice index>": code}`), and difficulty 1-5 (or keep `easy`/`medium`/`hard`; the model maps them to 2/3/4). Knowledge rows are keyed on `skill_id` strings, so no data migration is needed on our side. | Open |
| 2026-12-17 | Lane 6 (KM-core review) | Lane 2 | Sitting answers reach the knowledge model only through `knowledge.services.apply_attempt(attempt)`; `post_save` deliberately skips answers with an `attempt` (ACT-DX1 autosaves `correct=False`, and `bulk_create`/`.update()` fire no signal). Please add `from knowledge.services import apply_attempt` and call `apply_attempt(attempt)`: (1) in `backend/learning/services.py` `grade()`, right after `Answer.objects.bulk_create(log)` (line 179). This covers SAT-DX1 (`sat_dx.submit_module`, `sat_dx.py:142`) and the legacy diagnostic submit (`views.py:186`); (2) in `backend/learning/act_dx.py` `finish()`, after the scoring loop that sets `correct` with `.update()` (line 358), e.g. next to `update_mastery(...)` (line 374); (3) in the T1 runner, wherever a full-length or section sitting is scored. It is idempotent (ledger `knowledge.AppliedAnswer`), so calling it again on re-grade is safe. Until it is wired, sitting answers simply don't update knowledge. Update 2026-12-18: #29 (T1) wires all three through `learning/hooks.py` `attempt_graded` on commit; this row closes once #29 lands on `course-ui`. | Done in #29 |
| 2026-12-18 | Lane 6 (KM-predict) | Lane 2 | Behavior signals read two things from runner answers (ACT-DX1 already does the first): `Answer.time_ms` on every answer in full-length/section sittings and timed practice sets, and `Answer.response["desmos_used"]` (bool) when the Desmos calculator was opened on that question (T3). Without them, pacing and Desmos flags stay off for those sources. | Open |
| 2026-12-18 | Lane 6 (KM-predict review) | Lane 2 | `time_ms` is client-supplied and uncapped: `backend/learning/views.py:675` `ActDxAnswerSerializer.time_ms` has `min_value=0` but no `max_value`, and the same goes for the T1 runner's answer serializer. Add `max_value=3_600_000` (one hour) so a stale tab can't store absurd times. The knowledge model already caps each item at 3x its expected time, so this is defense in depth. | Open |
| 2026-12-18 | Lane 6 (KM-db review) | Lane 1 (#34) | FYI, no change needed: keep `apply_skill_crosswalk` after the content loaders in `deploy/start.sh`, as #34 has it (loaders, then `import_course_map`, then `apply_skill_crosswalk`). The loaders can recreate questions with no `map_skill`; the crosswalk re-tags them. If the crosswalk fails or is skipped, the knowledge model reads the fixtures and logs `N mapped questions have no map_skill`. | Open |
| 2026-12-17 | Lane 5 | Lane 2 | K0 `import_video_manifest`: `content/videos/manifest.csv` has 747 rows in the exact section 5 columns. Rows with no spec have `status=planned` (approved by Rahbe 2026-12-17, now first in the CONTENT_PLAN section 5 status list) and an empty `spec_path`; an empty status is invalid. Only `published` videos play. `skill_ids`, `lesson_slugs` and `depends_on` are `;`-separated. Upsert on `video_id`. (Updated 2026-12-17: the empty-status rule is replaced by `planned`.) | Done in #20 (K0) |
| 2026-12-18 | Lane 6 (KM-rec) | Lane 2 | `daily_goal_hit` analytics: `record_study` updates `DailyActivity` with `.update()` (no signal), so the knowledge model can't see the moment a goal is met. At the end of `backend/learning/services.py` `record_study()`, add `from knowledge.goals import check_daily_goal` and `check_daily_goal(user)`. It never raises, writes at most one row per student per day, and tracks the event once. Until then it is noticed lazily from `/api/knowledge/next-up/` and `state/` (props `detected: "later"`). | Done in [L2] daily goal (lane/2-daily-goal): `record_study` calls `check_daily_goal(user)` after each save. |
| 2026-12-18 | Lane 6 (KM-rec) | Lane 2 (and Lane 5 FYI) | `Lesson.slug` is `SlugField` (max 50), but 65 of the 271 course-map `lesson_slug`s are longer (up to 78), so those lessons can't be created at their course-map slug. Raise `Lesson.slug` to `max_length=120` (as `Skill.lesson_slug`), an additive `AlterField`. The recommender already finds lessons by course-map slug, by skill tag or by legacy skill tag. | Open |
| 2026-12-18 | Lane 6 (KM-feedback) | Lane 1 (F8) | Schedule the weekly content-feedback job with the other crons: `python manage.py knowledge_item_stats` once a week (e.g. Monday 06:00 ET). It stores a `ContentReport` for the ops console (`/ops/item-stats`), records a `JobRun`, and writes no files (CSVs only with `--out`, for local use). It only reads answers, so a rerun just adds a newer report. | Open |
| 2026-12-18 | Lane 3 (A2) | Lane 2 | `learning/management/commands/seed_demo_students.py`: demo profiles now get a birth month/year and terms acceptance (`accounts.consent.accept_terms`), so demo logins aren't stopped by A2's one-time "One quick thing" prompt and the Playwright smoke keeps passing. Three lines, made in the A2 PR because CI depends on it; please confirm or take it over. | Done in A2 PR, owner to confirm |
| 2026-12-18 | Lane 3 (A2) | AppShell owner (route via Lane 0) | `frontend/src/components/app/AppShell.tsx`: one import and one line in `ShellFrame` render `<DetailsNudge user={user} />` (new file `components/app/DetailsNudge.tsx`, Lane 3), so the skippable birth/terms prompt also shows in the app whenever `user.needs_details` is set (#28 review item 3). Please confirm or take it over. | Done in A2 PR, owner to confirm |
| 2026-12-18 | Lane 3 (B1) | Lane 1 | Done in the B1 PR, please confirm: `config/settings.py` adds `"billing"` to INSTALLED_APPS; `config/urls.py` adds `path("api/billing/", include("billing.urls"))`; `config/tests.py` adds `"api/billing/webhook/"` to PUBLIC_API (Stripe webhook, trusted by its signature, CSRF-free). Deploy needs env vars only Rahbe can set: `STRIPE_SECRET_KEY` (test key `sk_test_...`; anything else is refused unless `STRIPE_LIVE_OK=1`), `STRIPE_WEBHOOK_SECRET`, optional `STRIPE_PRICE_PRO` (else `manage.py stripe_test_setup` creates the price with lookup key `aptora_pro_monthly`). | Done in B1 PR, owner to confirm |
| 2026-12-18 | Lane 3 (B1) | Lane 2 | Server-side Pro gating for your views, all through `accounts.entitlements.has_pro`: `billing.gating.may_start_full_test(user, full_tests_started, resuming=False)` (one free full-test sitting, which can always be resumed with `resuming=True`; abandoning it gives no second one; all 20 with Pro), `billing.gating.may_open_unit(user, unit_is_locked)`, and the DRF permission `billing.gating.HasPro` (403 `{"code": "pro_required"}`). Please call them in the T1 runner's start endpoint and wherever locked course units are served; the client should show the upgrade card on `pro_required`. | Open |
| 2026-12-18 | Lane 3 (B1 review) | ops owner (Lane 0) | Done in the B1 PR, please confirm: `ops/control_views.py` user `delete` action now calls `billing.cancel.before_delete(u)` first (409 while a Checkout is open, 502 if Stripe can't confirm the cancel), the same gate as self-delete and Django admin delete. Five lines. | Done in B1 PR, owner to confirm |
| 2026-12-18 | Lane 3 (B2) | Owner of `App.tsx` / `routes.ts` (route via Lane 0) | Done in the B2 PR, please confirm: `routes.ts` adds `paths.pay = "/pay"` (the token rides in the `#t=` fragment) and `App.tsx` adds one lazy import and one `<Route>` for the new `pages/Pay.tsx` (Lane 3), where a parent pays for a student's Pro. | Done in B2 PR, owner to confirm |
| 2026-12-18 | Lane 3 (B2 review) | Owner of `frontend/src/lib/analytics.ts` | Done in the B2 PR, please confirm: `/pay` added to `APP_PREFIXES`, so the pay page never counts as a landing page or attribution `landing_path`. One word. | Done in B2 PR, owner to confirm |
| 2026-12-18 | Lane 3 (Linking) | Owner of `backend/family/*` (route via Lane 0; unassigned in LAUNCH_PLAN §4) | Linking codes, done in the Linking PR because the coordinator assigned the task to Lane 3. `family/views.py` gains `CodeView` (parent) and `JoinView` (student), `family/urls.py` gains `code/` and `join/`, plus new `family/linking.py` and `family/test_linking.py`. The code lives on `accounts.Profile.parent_code` (accounts 0007). Round 3 adds `family/0003_join_guess_count` (after F6's `family/0002`), an atomic per-student and per-IP guess counter. F6 (#38) also edits the imports at the top of `family/views.py`, which makes a small textual merge. Please confirm or take it over. | Done in Linking PR, owner to confirm |
| 2026-12-18 | Lane 3 (Linking) | Lane 1 (config), AppShell owner (route via Lane 0) | #45 review fixes: `config/settings.py` gains one throttle rate, `family_join` (60/hour; failed codes also have a daily cap in `family/linking.py`). `components/app/AppShell.tsx` `Guard` calls `stashInviteToken()` (one import, one line) so an invite token in the URL fragment (`#parent=...`) survives the sign-in and onboarding redirects without going into `?next=`. | Open |
| 2026-12-17 | Lane 5 | Lane 1 | CI: run the content validators on every PR: `python3 -I content/course-map/validate.py`, `python3 -I content/videos/validate_manifest.py` and `python3 -I content/videos/test_validate_manifest.py` (standard library only, about 2 s). LAUNCH_PLAN section 8 asks for the manifest validator in CI. | Done in #19 |
| 2026-12-17 | Lane 5 | Lane 4 | C5: `content/course-map/interactives.csv` maps every game to course-map skills by its real slug. Tag each game round's items with these `skill_ids`. A or B is mapped to the 31 grammar skills for its rework; the other games' rows list the skills their current items cover. | Open |
| 2026-12-18 | Lane 1 (F4 follow-up) | Lane 2 (T3 Desmos) | The site-wide CSP no longer allows `'unsafe-eval'`, which Desmos's `calculator.js` needs. Put the shared `DesmosCalculator` in a same-origin iframe page (e.g. `/embed/desmos`) and decorate only that page's view with `config.security.csp_allow(script_src=["'unsafe-eval'"], frame_ancestors=["'self'"])` and also `@xframe_options_sameorigin` (Django's `XFrameOptionsMiddleware` sends `X-Frame-Options: DENY` otherwise). `frame-src` already allows `'self'`, so the app pages can embed it. | Done in the T3 PR (#32): the frame page is `/api/learning/embed/desmos/`, with `csp_allow` and `xframe_options_sameorigin`. |
| 2026-12-18 | Lane 2 (T3) | Lane 1 | Desmos needs its key at **build** time (Vite inlines `VITE_DESMOS_API_KEY`). The `Dockerfile` frontend stage only passes `VITE_API_BASE_URL`: add `ARG VITE_DESMOS_API_KEY` and `ENV VITE_DESMOS_API_KEY=${VITE_DESMOS_API_KEY}` next to it, and set the variable in Railway's build env. Without it the Calculator button is simply hidden. Setting the production variable needs Rahbe's yes. | Open |
| 2026-12-18 | Lane 5 | Lane 2 | K0 `load_content` for course-map lessons: 51 strategy and Desmos Playbook drafts are in `backend/learning/content/course_drafts/<unit_id>/<skill_id>.json`, written to the agreed contract (`unit_id`, `skill_ids` from the course map, `behaviors`, `interactives`, `videos`, and `{"kind":"video","provider":"mux","video_id":...,"minutes":n}` steps). Today's loader reads catalog slugs under `course/<exam>/<course>/<unit>/`, so these files are not loaded yet. Please teach `load_content` to read `course_drafts/` (or tell me the target path) and map `skill_ids` to `Lesson.skills`, question `skill_id`/`secondary_skill_ids` to `map_skill`/`secondary_skills`, and `difficulty` 1 to 5 to easy/medium/hard (1-2 easy, 3 medium, 4-5 hard, unless you prefer another split). **Publish safety (required before the loader reads `course_drafts/`):** add a draft gate, so `status: draft` lessons are skipped or hidden from students until Rahbe publishes them, and leave out `ACT-SCI-U00` entirely until Rahbe confirms that Kentucky's state test includes Science. Format: `course_drafts/README.md`; check: `validate_drafts.py`. | Open |
| 2026-12-18 | Lane 5 | Lane 2 | T3 `desmos` lesson step (new kind, used by the 11 Desmos Playbook lessons): `{"kind":"desmos","title","prompt","expressions":[{"latex"}],"viewport":{xmin,xmax,ymin,ymax},"steps":[text],"check":{"type":"point"\|"value"\|"expression","answer"},"when_faster"}`. Until the step renders, please show `prompt`, `steps` and `when_faster` as text. The Desmos key stays in `VITE_DESMOS_API_KEY` only. | Done in the Desmos lesson block PR (lane/2-desmos-block): the step renders with the calculator inline and grades point, value and expression checks. |
| 2026-12-18 | Lane 4 (S1) | Lane 2 (owner of `learning` models) | **Scoped exception, approved by the orchestrator.** S1 adds `StudyProfile.test_preset`, `current_score` and `school` in one migration (`learning/migrations/0018_studyprofile_presets.py`, after K0's 0017), the matching `ProfileSerializer` fields with validation, a read-only `preset`, and `presets` in the profile GET (`learning/views.py`). The Kentucky preset lives only in `learning/content/test_dates.py` `PRESETS` (month only, `date: None` until Rahbe has the exact day). No other model changes. If T1 or F6 lands a learning migration first, Lane 4 renumbers before merge. | Done in S1 |
| 2026-12-18 | Lane 4 (C5) | Lane 5 | **A or B grammar pairs.** A or B is now "two sentences, pick the one punctuated correctly", built from the in-house Comma Splice Sprint bank, so it only exercises `BOTH-ENG-U02-S02` and `-S06` of its 31 mapped grammar skills. Please write pairs for the rest, in-house, as `(skill_id, correct sentence, incorrect sentence, why)`; ideally the same sentence fixed two ways. Lane 4 will load them through a game bank like `SPLICES`. Also in `backend/learning/content/games.py`: the `a-or-b` row still says skill `sat-linear-equations` and "Two answers, one is right" (suggest "Two sentences, one is punctuated correctly."). In `interactives.csv`, all 13 games now report per-skill results (`needs_wiring` can become `ready` once #18 is live). | Open |
| 2026-12-18 | Lane 4 (C5) | Lane 5 | **Skill tags in the game banks.** Comma Splice Sprint items are tagged by key in `frontend/src/games/skills.ts` (`SPLICE_SKILLS`), and Transition Match and Context Clues have one skill each. A new bank item has no tag until it's added there, so it isn't reported. Better: add a `skill_id` to each item in `game_items.py` and return it from `/games/<slug>/items/`; the frontend will prefer it. That needs a `GameItem` field, which is Lane 2's model. | Open |
| 2026-12-18 | Lane 4 (C5) | Lane 5 | **Boss Level unit reviews need items.** `/app/games/boss-level?unit=<unit id>` only uses that unit's skills and opens once a unit has 6 distinct tagged questions (`frontend/src/games/bossUnits.ts`). Today that's only `BOTH-MATH-U01`; `BOTH-MATH-U04` has 3 distribution questions. More units need game items mapped to `boss-level` in `interactives.csv`. | Open |
| 2026-12-18 | Lane 4 (C5) | Lane 2 (Learn pages) | Link the Boss Level unit review from the end of a unit: `/app/games/boss-level?unit=<course-map unit id>`, for the units `bossUnits()` in `frontend/src/games/bossUnits.ts` returns (today `BOTH-MATH-U01`, Linear Equations and Inequalities). | Done in [L2] Boss Level link (lane/2-boss-link): the unit page shows a "Unit review: Boss Level" card under its chapters for any unit whose code `bossUnits()` returns. |
| 2026-12-18 | Lane 2 (T2) | Lane 4 | `Account.tsx` Extended time row: the description says it adds 50% to timed practice sets; with T2 it also gives time and a half on ACT practice tests and the ACT diagnostic (fixed when a sitting starts). Suggested: "Adds 50% time to timed practice sets, practice tests and the ACT diagnostic (not official accommodations)". | Open |
