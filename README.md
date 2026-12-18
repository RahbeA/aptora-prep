# Aptora (aptoraprep.com)

React + TypeScript + Tailwind front end, Django REST Framework back end, SQLite storage.

## Front end structure

| Path | What |
| --- | --- |
| `frontend/src/routes.ts` | Every URL and tab title. Add new pages here first |
| `frontend/src/App.tsx` | Router. URLs follow the Claude Design `Index` map: `/sat`, `/act`, `/pricing`, `/parents`, `/about`, `/faq`, `/blog`, `/terms`, `/privacy`, `/contact`, `/login`, `/signup`, `/forgot-password`, `/reset-password`, `/verify-email`, `/waitlist` |
| `frontend/src/components/app/` | Signed-in app frame: `AppShell` (login/role guard + layout), `AppNav`, `SectionTabs`, `PageHeader` |
| `frontend/src/components/ds/` | Shared components from the design system: meters, controls, states, `Dialog`, toasts |
| `/dev/design-system`, `/dev/states` | Internal pages showing every shared component live (not linked, not indexed) |
| `frontend/src/pages/app/Placeholder.tsx` | Stand-in for app pages not built yet; swap each route in `App.tsx` as pages land |
| `frontend/src/content/` | Page copy kept out of components: exams, FAQ, legal text, blog posts |
| `frontend/src/pages/Pricing.tsx` | Plan prices (placeholders; also quoted on the Parents page) |
| `frontend/src/pages/` | One file per page |
| `frontend/src/components/home/` | Home page sections |
| `frontend/src/components/waitlist/` | Waitlist page sections (still posts to `/api/waitlist/`) |
| `frontend/src/components/SiteNav.tsx`, `SiteFooter.tsx` | Shared header and footer for public pages |
| `frontend/src/components/Ace.tsx`, `ace/engine.ts` | Ace and the animation engine (port of `ace-engine.js`): `mood`, `intro`, `onView`, `dir`, `ref.play()`, `AceEngine.emit()` |
| `frontend/src/content/blog.ts` | Blog posts |
| `frontend/src/lib/api.ts`, `lib/auth.ts` | API calls (session cookie + CSRF) and the shared login state (`useAuth()`) |
| `frontend/scripts/prerender.mjs` | Pre-renders the routes in `PRERENDERED`; other routes get `dist/app.html` from Django |

## Run it locally (two terminals)

```bash
docker compose up -d   # Postgres 16 on localhost:5432
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DJANGO_DEBUG=1
export DATABASE_URL=postgres://aptora:aptora@127.0.0.1:55432/aptora
python manage.py migrate
python manage.py load_content
python manage.py createsuperuser
python manage.py runserver
```

Without `DATABASE_URL` and with `DJANGO_DEBUG=1`, Django falls back to SQLite and prints a warning. Production (`DJANGO_DEBUG=0`) requires `DATABASE_URL`.

```bash
cd frontend
npm install
npm run dev          # http://localhost:5173, /api is proxied to Django
```

Signups: http://localhost:8000/admin/ (select rows, then "Export selected signups as CSV").
Tests: `DJANGO_DEBUG=1 python manage.py test waitlist`

## Deploy on Railway

The repo deploys as **one Railway service**: the `Dockerfile` builds the React site, and Django
serves it (via WhiteNoise) alongside `/api` and `/admin` on the same domain. No CORS, no Caddy.
`railway.json` tells Railway to use the Dockerfile and to healthcheck `/healthz`.

1. Push this repo to GitHub, then in Railway: **New Project → Deploy from GitHub repo**.
2. **Add a Postgres database** (New → Database → PostgreSQL) and share `DATABASE_URL` with the
   web service. Enable backups / point-in-time restore. Cut over from SQLite with
   `docs/postgres-cutover.md` — do not point production at Postgres until that runbook is done.
3. **Variables** (service → Variables):

   | Variable | Value |
   | --- | --- |
   | `DJANGO_SECRET_KEY` | a long random string (`python -c "import secrets; print(secrets.token_urlsafe(50))"`) |
   | `DATABASE_URL` | from the Railway Postgres plugin (internal URL) |
   | `NUM_PROXIES` | `1` |
   | `DJANGO_SUPERUSER_USERNAME` | your admin username (first deploy only) |
   | `DJANGO_SUPERUSER_EMAIL` | your email (first deploy only) |
   | `DJANGO_SUPERUSER_PASSWORD` | a strong password (delete this variable after the first deploy) |

4. **Settings → Networking → Generate Domain.** The `*.up.railway.app` domain is trusted
   automatically (`RAILWAY_PUBLIC_DOMAIN`). Redeploy once after generating it.
5. **Custom domain:** add `aptoraprep.com` (and `www`) under Networking, create the DNS records
   Railway shows, then set
   `DJANGO_ALLOWED_HOSTS=aptoraprep.com,www.aptoraprep.com` and
   `DJANGO_CSRF_TRUSTED_ORIGINS=https://aptoraprep.com,https://www.aptoraprep.com`.
6. Submit one real signup on the live site and confirm it appears at `/admin/`.
7. Back up: use Railway Postgres backups (and PITR), or periodically export from `/admin/` / `/ops`.

Migrations run on every boot (`deploy/start.sh`). Postgres can be shared across replicas; start
with one and scale workers via `WEB_CONCURRENCY` once the cutover is done.

### Other hosts

`deploy/Caddyfile` is still here for a plain VPS: build `frontend/dist`, run
`deploy/start.sh` (or `gunicorn config.wsgi`), and point Caddy at it. **Set `NUM_PROXIES=1` behind Caddy.**
Without it (the default off Railway is `0`) every request appears to come from `127.0.0.1`, so per-IP limits
(sign-in throttles, the parent-code guess cap) treat all visitors as one address and the audit log loses
real IPs. By default Caddy's `reverse_proxy` **replaces** any incoming `X-Forwarded-For` with the address that
connected to it, so with Caddy alone that one value is the client and `NUM_PROXIES=1` is right.
Behind Cloudflare, Caddy only sees Cloudflare's addresses. Set `NUM_PROXIES=2` **and** tell Caddy to trust
Cloudflare, so it keeps Cloudflare's header and appends to it instead of replacing it. Put this in the global
options block at the top of the Caddyfile, with Cloudflare's current ranges from https://www.cloudflare.com/ips/:
```
{
	servers {
		trusted_proxies static <Cloudflare IPv4 and IPv6 ranges>
	}
}
```
Without `trusted_proxies`, every visitor would appear to come from a Cloudflare address.

## Accounts

`backend/accounts`: Django sessions, username = email, plus a `Profile` (role student/parent, grade, email_verified).
Endpoints under `/api/auth/`: `me/`, `signup/`, `login/`, `logout/`, `verify/`, `verify/resend/`,
`password/forgot/`, `password/reset/check/`, `password/reset/`. Tests: `DJANGO_DEBUG=1 python manage.py test accounts`.

Email: with no email settings, verification codes and reset links print in the Django terminal (locally) or the
Railway deploy logs, which is how you test. For real delivery on Railway set `RESEND_API_KEY` and
`DEFAULT_FROM_EMAIL` (an address on a domain verified in Resend, e.g. `Aptora <no-reply@aptoraprep.com>`).
Railway's Hobby plan blocks SMTP, so the `EMAIL_HOST` SMTP settings only work on Railway Pro or other hosts.

### Google sign-in (Firebase)

Firebase is used only to prove a Google identity. The browser opens Google's account picker through the Firebase
JS SDK (loaded lazily, in-memory persistence, so Firebase never holds its own session), gets a Firebase ID token and
posts it to `/api/auth/google/`. The backend checks the token's signature against Google's public certs (cached),
the audience (`FIREBASE_PROJECT_ID`), the issuer, `email_verified` and that the provider was `google.com`, then
starts the normal Django session. Django stays the only source of truth for users, roles and sessions.

- Known Google account (matched by Firebase uid in `accounts.GoogleIdentity`) → signed in, even if the Aptora email changed.
- Email already has an Aptora account → Google is linked and they're signed in. If that account was never
  verified, its password is dropped, because Google just proved someone else owns the address.
- New email → `{needs_profile: true}`; the page asks for account type, grade and terms, then the account is created
  already verified, with no password. Those users can set one under Settings → Sign-in, which also connects or
  disconnects Google (`google/link/`, `google/unlink/`; disconnect needs a password first). Deleting a Google-only
  account is confirmed by typing the email. Admin accounts can't use Google.

Railway variables: `FIREBASE_PROJECT_ID`, `FIREBASE_API_KEY`, `FIREBASE_AUTH_DOMAIN`, `FIREBASE_APP_ID` (from the
Firebase web app config; these are public values). They're served from `/api/auth/providers/` at runtime, so no
rebuild is needed. With any of them missing the Google buttons simply don't show. `SECURE_CROSS_ORIGIN_OPENER_POLICY`
is `same-origin-allow-popups` so the Google popup can report back.

## Learning (content, diagnostic, progress)

`backend/learning`:
- **Content lives in code:** `learning/content/catalog.py` (courses, units, skills, prerequisites, diagnostic
  questions) and `learning/content/lessons.py` (lessons and their graded knowledge checks).
  `deploy/start.sh` runs `python manage.py load_content` on every boot, which creates or updates by slug.
  Never rename or reuse a slug once students have progress against it. Content removed from the files stays
  in the database until you delete it in the admin.
- **How the app maps it:** a section is a course (SAT Math), a domain is a unit (Algebra), and each skill has
  its own chapter. A chapter can hold several lessons. Lesson steps are `idea`, `worked`, `try` (ungraded) and
  `check` (graded on the server); the format is documented at the top of `lessons.py`.
- **Mastery** (`learning/mastery.py`, levels only go up): Familiar after a lesson on the skill (or a perfect
  diagnostic on it); Proficient after 10 medium or hard answers with 8 of the latest 10 right; Mastered after hard
  questions right on two days at least a week apart. A skill is locked while a prerequisite that has a lesson is
  below Familiar. Every graded answer goes in the `Answer` log; only the first try at a lesson check counts.
- **Test dates:** `learning/content/test_dates.py`. Update every summer; past dates hide themselves.
- **Rules:** `learning/services.py` (scoring, mastery, XP, streaks, today's plan). Practice score ranges
  are estimates and are labelled that way everywhere.
- **API:** `/api/learning/` `summary/`, `profile/`, `diagnostic/start/`, `attempts/<id>/` (+ `save/`, `submit/`, `results/`),
  `courses/`, `courses/<slug>/`, `units/<slug>/`, `chapters/<slug>/`, `lessons/<slug>/` (+ `progress/`, `check/`,
  `complete/`), `skills/?course=`, `skills/<slug>/`.
- **Local setup:** after `migrate`, run `python manage.py load_content`.

## Practice, mistakes and Ask Ace

- **Question bank:** diagnostic questions, lesson checks and `learning/content/practice.py` all count as practice
  questions. Student-produced responses list their accepted answers in `spr` (numbers compare by value, so 7/2 = 3.5).
- **Sessions** (`learning/practice.py`): picked for you (three weakest skills), custom, one skill, Quick 5, timed set
  (answers shown at the end), today's question (one per day, +15 XP), single question and mistake review.
  Only the first answer to each question counts; retries are for learning.
- **Mistake review:** every missed question (diagnostic, lesson check or practice) becomes a review item. Two correct
  answers on different days clear it. "Save" on a question keeps it in the Saved tab.
- **Ask Ace** (`learning/tutor.py`): no AI provider is connected yet. Set `AI_PROVIDER`, `AI_API_KEY` and `AI_MODEL`
  on Railway and fill in `_call_provider` in `tutor.py`. Until then the chat input is disabled with a short note, and
  the parts that don't need AI still work: going over a mistake with its saved explanation, "Similar problem",
  Quick 5 and today's question. Chats are private to the student and limited to 60 messages an hour.

## Tests, progress, goals, flashcards and games

- **Tests page:** diagnostics for both exams (retakes allowed; each one shows up in Progress). Full-length and
  section tests are listed as coming soon until those question sets exist.
- **Progress:** practice range from diagnostics, unit accuracy on medium and hard questions (shown once a unit
  has 3 answers), a 7-week study heatmap and test history. No projections are made.
- **Goals:** daily goal ring, 14-day streak strip, weekly targets (study time = daily goal × planned days; 3 lessons,
  50 questions and 5 cleared mistakes are set in `learning/progress.py` as `WEEKLY`), milestones and private
  personal goals. Achievements are defined in `progress.catalog()` and stored the first time they're earned.
- **Flashcards:** decks live in `learning/content/flashcards.py`; missed questions become cards automatically.
  Spacing: "Got it" 1 day then ×2.5, "Know it" 4 days then ×3.5, "Still learning" brings it back the same day.
  Up to 10 new cards a day.
- **Games:** catalog in `learning/content/games.py`, round content in `frontend/src/content/games.ts` (Percent Blitz
  and Cancel Out generate their questions). The server caps scores at 400 per correct answer. Correct answers earn
  XP (up to 30 a round); games don't change mastery levels.

## Account, notifications, search and parents

- **Settings** live in `Profile.prefs` (keys and defaults in `backend/accounts/prefs.py`). Display settings (larger text, reduce motion, dyslexia-friendly passages) are applied by `PrefsEffects` as classes on `<html>`. Extended time multiplies timed practice sets by 1.5. Ace's color and accessory are saved to the account and synced to the browser.
- **Notifications** (`accounts.Notification`) are created once per key. Student reminders and achievements are generated from study data in `learning/notify.py`; parent and student connection events come from `family/`.
- **Search** (`/api/learning/search/?q=`) covers lessons, skills, practice questions and flashcards.
- **Download my data** returns JSON of everything stored for the account. **Delete account** needs the password and removes everything.
- **Parents** (`backend/family/`): a parent invites a student's email; the student accepts in Settings and picks what to share (time, progress, tests, goals, attention). Every parent view checks those choices. Tutor chats, notes and individual answers are never exposed.
- **Scheduled jobs**: two Railway cron services run `deploy/cron.sh digests` (daily `send_digests`: Sunday weekly reports, the monthly report on the 1st, student weekly emails, 2-day streak alerts) and `deploy/cron.sh actillion` (`actillion_nightly`, then `actillion_generate --days 21`). Every job is safe to run twice. Setup, schedules (UTC) and checks: [`docs/scheduled-jobs.md`](docs/scheduled-jobs.md). Set `SITE_URL` so links in emails point at your domain.
- Payments aren't wired up yet; Subscription sections say the account is on the free plan.

## Admin console (/ops)

An internal console for the founders, separate from student and parent accounts.

- **Create the first owner** (once, from a Railway shell or locally): `python manage.py create_owner you@example.com --name "Your Name"`. Sign in at `/ops/login`; two-factor setup (authenticator app plus 8 recovery codes) is required before anything else unlocks. Invite your cofounder from the Admins page.
- **Pages:** Analytics, Database (read-only browser with a filter builder and CSV export), Content (draft, publish, version history, preview), Audit log, Control, Admins and Settings. Press ⌘K / Ctrl+K anywhere to search users, content and audit entries.
- **Privacy:** tutor chats, lesson notes and personal goals are masked everywhere. Only owners can reveal them; it needs a reason, lasts 15 minutes and is logged. Emails are partly masked in lists.
- **Audit log:** every admin action, sign-in, failed sign-in, digest run and account self-deletion is recorded in `ops.AuditEvent`, which refuses edits and deletes in code.
- **Content editing:** content now lives in the database. The files in `learning/content` still seed it, and `load_content` still runs on every deploy, but anything published from the console is marked `console_edited` and is never overwritten. Flashcards and the game item banks moved into the database too (`FlashDeck`, `FlashCard`, `GameItem`).
- **Control switches** (maintenance, sign-ups, parent invites, AI tutor, email) take effect within about 10 seconds. The `MAINTENANCE_MODE` env var still works and overrides the console. Feature flags and the announcement banner are served from `/api/status/`.
- **Settings:** set `APP_ENV=production` (or `staging`) on Railway so the console shows the right environment badge.

## Maintenance mode

Set `MAINTENANCE_MODE=1` on Railway (optional: `MAINTENANCE_UNTIL="6:00 AM ET"`, `MAINTENANCE_MESSAGE`).
Every page shows the maintenance screen (HTTP 503) and the API returns 503; the admin and `/healthz` keep working.
Remove the variable to bring the site back.

## Contact form

`backend/contact`: `POST /api/contact/` saves each message (Admin → Contact messages, tick "handled" when answered).
Set `CONTACT_NOTIFY_EMAIL` to also get each one by email (needs the `EMAIL_HOST` settings above).

## API

`POST /api/waitlist/` with JSON `first_name`, `email`, optional `role` (student, parent, educator),
`signup_location`, `utm_source`, `utm_medium`, `utm_campaign`, `referrer`, `referred_by_code`,
`source_content` (a slug such as `diagnostic_math`), `source_score` (such as `7/10`).

Returns `200 {"ok": true}` (also for repeat emails, so nobody can probe who signed up),
`400` with `errors`, or `429` when rate limited (60/hour per IP, `WAITLIST_THROTTLE` to change).
Rate limits are counted per gunicorn worker; use a shared cache if you need them exact.

To use your existing Django project instead, copy the `waitlist` app into it, add it,
`rest_framework` and the throttle rate to settings, include `waitlist.urls` under `api/`, and migrate.

## Free diagnostics and content attribution

`/diagnostics/` lists four free 10-question diagnostics: `/diagnostics/math/` ("Can You Beat Ace?"),
`/diagnostics/english/`, `/diagnostics/reading/` and `/diagnostics/science/`, plus the balance-scale
simulator from the course at `/simulators/balance/` (`frontend/src/components/sims/`, copied from the
`course-ui` branch). Each ends with a waitlist form.

Every signup records which content brought the person in:

| Column | Example | Meaning |
| --- | --- | --- |
| `source_content` | `diagnostic_math`, `simulator_balance` | Last diagnostic (or other content) they finished in that tab. Blank = came straight to the waitlist. |
| `source_score` | `9/10` | Their result on it. |
| `signup_location` | `diagnostic_math_results` | Which form they used. |

If someone finishes a diagnostic and then signs up from the home page, `source_content` still
credits the diagnostic. For a repeat email, the first source is kept. In the admin, filter by
**source content**, or export to CSV.

To add new content (for example a simulator): give it a page, call
`recordContentSource("simulator_<name>", score)` from `frontend/src/lib/source.ts` when the user
finishes, and end it with `<WaitlistForm location="simulator_<name>_results" source={{ content: "simulator_<name>", score }} />`.
Add the page to `frontend/src/routes.ts` so it gets pre-rendered.

## Email alert for every new signup

Each brand-new signup emails the team (repeat signups don't). Set these on Railway:

| Variable | Value |
| --- | --- |
| `WAITLIST_NOTIFY_EMAILS` | Comma-separated addresses to alert |
| `RESEND_API_KEY` | API key from [resend.com](https://resend.com) (Railway blocks SMTP on free plans, so this goes over HTTPS) |
| `SITE_URL` | Optional, defaults to `https://www.aptoraprep.com`; used for the email's images and admin link |
| `WAITLIST_NOTIFY_FROM` | Sender, e.g. `Aptora <waitlist@aptoraprep.com>`. Its domain must be verified in Resend |

With no `WAITLIST_NOTIFY_EMAILS`, nothing is sent. Without Resend, Django's SMTP settings (`EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_PORT`) are used instead. Sending happens after the signup is saved, on a background thread, so a failing email never blocks a signup. See `backend/waitlist/notify.py`.

## Where to change things

| What | File |
| --- | --- |
| Contact email, social links | `frontend/src/config/site.ts` |
| API base URL | `VITE_API_BASE_URL` (see `frontend/.env.example`) |
| API calls | `frontend/src/lib/waitlist.ts` |
| Analytics provider | `frontend/src/lib/analytics.ts` |
| Diagnostic questions | `frontend/src/diagnostics/*.ts` |
| Pages and their titles | `frontend/src/routes.ts` |
| Ace and his animations | `frontend/src/components/Ace.tsx`, `src/index.css` |
| Confirmation email / email tool sync | marked hook in `backend/waitlist/views.py` |
| Referral program | `?ref=` is already stored; add a referral code field to the model |

## Before launch

- Have the Privacy Policy and Terms reviewed (`frontend/public/`). Your audience includes minors.
- Add a real contact email, in the site config and in the Privacy Policy.
- No confirmation email is sent yet.
- The logo is a hand-traced SVG of your PNG; swap in an original vector if you have one.
