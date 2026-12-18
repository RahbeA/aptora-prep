# Production cutover runbook: SQLite to Postgres (Dec 28, 2026)

For Rahbe. You run every step yourself. Nothing here has been run against production.

Each command block says where it runs:

- **Laptop**: your Mac, in a checkout of `aptora-prep`, with the Railway CLI linked to the Aptora project.
- **Railway shell**: inside the running web container. Open it from the laptop with `railway ssh --service "$WEB"`, then **paste the setup lines from section 1 first**. Type the commands at its prompt and leave with `exit`. A redeploy ends the session; open a new one and paste the setup again.

The whole move was rehearsed locally from a production-shaped database (see "What the rehearsal showed" at the end).

---

## 0. What changes and what you decide

**Today.** Production runs `main` on SQLite at `/data/db.sqlite3`, a Railway volume. The code is two apps: the waitlist and Actillion.

**After the cutover.** Production runs a pinned commit of `course-ui` on Railway Postgres.
- `course-ui` refuses SQLite when `DJANGO_DEBUG` is off. That's why the database and the code move together.
- `/` is still the waitlist landing page, because `LAUNCHED = false`.
- `/app` (sign up, diagnostic, lessons) **can be reached by URL from Dec 28**, though nothing links to it.
- **Decided (approved by Rahbe 2026-12-18):** app sign-ups stay closed from the cutover until launch. Step B6 closes them, and section F reopens them on Jan 15. The waitlist on `/` keeps taking signups the whole time.

**How writes are frozen.** `main` has no maintenance mode. The first deploy of the new code uses `CUTOVER_HOLD=1`:
- the old container stops, so SQLite gets no more writes;
- the new code answers 503 everywhere except `/healthz` and `/api/status/`;
- it never touches the empty Postgres database.

The load then runs inside that container. The container has the new code, the SQLite volume and the private Postgres network, so nothing needs to be uploaded.

**The SQLite file is never modified.** The load reads it through a read-only snapshot. Rolling back means redeploying `main`, which reads that same untouched file.

**What gets copied.**
- Every table: users (ids and password hashes kept), waitlist signups (all attribution fields, microsecond timestamps) and all of Actillion.
- Not copied: login sessions (everyone, including you in `/admin`, signs in again), Django's admin action log, and contenttypes and permissions, which `migrate` recreates.

---

## 1. Settings you'll use

Run this on the **laptop**, once per terminal:

```sh
cd ~/path/to/aptora-prep          # your checkout
railway link                      # pick the Aptora project and the production environment
railway service list              # note the web service's exact name
export WEB="<web service name>"   # e.g. aptora
export PG="Postgres"              # the database service's name after step A1 (Railway's default)
export SITE="https://www.aptoraprep.com"   # the address people use: www or the apex, whichever is live
```

**Railway shell setup.** Paste these lines first in every Railway shell. It isn't documented whether `railway ssh` gives the shell the service's variables, so the snippet loads them from the running app (process 1) when they're missing. Values are quoted safely, and nothing is printed except whether `DATABASE_URL` is set:

```sh
cd /app/backend
[ -n "${DATABASE_URL:-}" ] || eval "$(python -c 'import shlex; env = (l.split("=", 1) for l in open("/proc/1/environ").read().split("\0") if "=" in l); print("\n".join("export %s=%s" % (k, shlex.quote(v)) for k, v in env if k.isidentifier()))')"
[ -n "${DATABASE_URL:-}" ] && echo "DATABASE_URL is set" || echo "DATABASE_URL is MISSING"
```

From B2 on, it must print `DATABASE_URL is set`. Before B2 (for example in A5), the web service has no `DATABASE_URL` yet, so `DATABASE_URL is MISSING` is expected there and harmless.

**Copying a file to the laptop.** With CLI 5.26 the `--service` option goes before `download`:

```sh
railway service files --service "$WEB" download /data/some-file ./some-file
```

If that refuses a path on the volume, stream it through `railway ssh` instead. The result is byte-identical:

```sh
railway ssh --service "$WEB" -- base64 /data/some-file | base64 -d > ./some-file
```

---

## Part A. Before Dec 28 (no downtime)

### A1. Create the Postgres service (laptop or dashboard, any day before)

This is the paid service from decision 14. Dashboard path: **New → Database → PostgreSQL**. Or, from the laptop:

```sh
railway add --database postgres
```

- Leave the service named `Postgres`, or set `PG` to its real name.
- Don't connect it to the web service yet.
- Write down the Postgres major version shown on its page, for the backup tools in section D.

### A2. Turn on daily backups (dashboard)

1. Open the **Postgres** service, then **Settings → Backups**.
2. Select **Daily**. Railway keeps each daily backup for 6 days.
3. Also select **Weekly** (kept 27 days). Weekly is optional but recommended.

On a Pro workspace, a new template database may already have schedules on; check that they're on. If there's no Backups tab, use the fallback in section D2.

Also open the **web** service (it holds the `/data` volume), go to **Backups**, and take a **manual backup** of the SQLite volume. This is your rollback copy at the volume level.

### A3. Pick the release commit and give it a branch (laptop)

**Approved by Rahbe 2026-12-18.**

Pick the `course-ui` commit you approve, by its full SHA, with CI green. It must include this runbook's PR (#34), which adds the hold mode and the load scripts. The service will deploy from a branch called `production` that points at exactly that commit, so a push to `main` or a merge into `course-ui` can't change production by accident.

```sh
git fetch origin
git log --oneline -5 origin/course-ui                      # choose the commit
export SHA=<full 40-character sha you approve>
git merge-base --is-ancestor "$SHA" origin/course-ui && echo "on course-ui" || echo "NOT on course-ui: pick a course-ui commit"
git merge-base --is-ancestor "$(gh pr view 34 --json mergeCommit -q .mergeCommit.oid)" "$SHA" && echo "includes #34" || echo "MISSING #34: pick a later commit"
gh api "repos/RahbeA/aptora-prep/commits/$SHA/check-runs" -q '.check_runs[] | "\(.name): \(.conclusion)"'   # all success
git push origin "$SHA:refs/heads/production"
git ls-remote origin refs/heads/production                 # must show exactly $SHA
```

### A4. Check the variables (laptop)

This lists variable **names only**, so no secret values are printed:

```sh
railway variable list --service "$WEB" --kv | cut -d= -f1 | sort
```

These must be present:
- `DJANGO_SECRET_KEY`
- `DJANGO_ALLOWED_HOSTS` (your domain or domains)
- `DJANGO_CSRF_TRUSTED_ORIGINS` (`https://` + domain)
- `SQLITE_PATH` (expected value `/data/db.sqlite3`)

**`SITE_URL`** must be your real public address. The new code's default is the apex `https://aptoraprep.com`, while `main`'s default was `www`. Emails and share links use it. To check it and set it if needed:

```sh
railway variable list --service "$WEB" --kv | grep '^SITE_URL='
railway variable set "SITE_URL=$SITE" --service "$WEB" --skip-deploys
```

**`NUM_PROXIES`** must be 1 on Railway, so throttles and the audit log see the real client IP. First check whether Cloudflare is in front of the site:

```sh
curl -sI "$SITE" | grep -i '^cf-ray' && echo "Cloudflare is in front: use NUM_PROXIES=2" || echo "No Cloudflare: use NUM_PROXIES=1"
railway variable set NUM_PROXIES=1 --service "$WEB" --skip-deploys     # or 2 if Cloudflare
```

**Staging service variables.** If you run a staging copy of the web service, it needs its own values, never production's:
- `SITE_URL` = the staging service's own public URL (for example its `*.up.railway.app` address). Family emails (parent invites, reports, alerts), ops invites and password resets build their links from `settings.SITE_URL`, which defaults to `https://aptoraprep.com`. Without it, a staging invite email sends people to production.
- `APP_ENV=staging`, so the ops console shows the staging badge.
- Its own `DATABASE_URL` (a staging Postgres, never production's) and its own `DJANGO_SECRET_KEY`.

Check it on the staging service (names and the one value only):

```sh
railway variable list --service "<staging web service>" --environment staging --kv | grep -E '^(SITE_URL|APP_ENV)='
```

`SITE_URL` must print the staging address, not `aptoraprep.com`.

Optional variables the app reads:
- `FIREBASE_PROJECT_ID`, `FIREBASE_API_KEY`, `FIREBASE_AUTH_DOMAIN`, `FIREBASE_APP_ID` (Google sign-in in `/app`);
- `RESEND_API_KEY`, `WAITLIST_NOTIFY_EMAILS` (signup alerts, unchanged from today);
- `DEFAULT_FROM_EMAIL`;
- `KNOWLEDGE_SEED_SINCE` (diagnostic-seeded starting levels; see B6c for its value and format).

The site starts without them. To check the seed setting (one value only):

```sh
railway variable list --service "$WEB" --kv | grep '^KNOWLEDGE_SEED_SINCE='
```

The new build sends HSTS (one year) and redirects HTTP to HTTPS. The site is already HTTPS-only on Railway, so nothing changes for visitors.

### A4b. Copy `railway.json` into the dashboard (before Jan 1)

**Approved by Rahbe 2026-12-18.** Do it even if Railway's cutoff moves: the dashboard values match the release's `railway.json`, so nothing changes while the file is still read.

Railway stops reading `railway.json` (Config as Code) on **2027-01-01**, a hard cutoff: https://docs.railway.com/guides/config-as-code. After it, the web service falls back to its dashboard settings. Set them now so nothing changes on New Year's Day. In the web service, open **Settings → Deploy**:
- **Healthcheck Path:** `/healthz`
- **Healthcheck Timeout:** `300`. The start script runs `migrate` and the content loaders and importers before the web server listens. With a volume attached, Railway stops the old container first, so a deploy that misses its healthcheck window is an outage. `railway.json` in the release also says 300. A5 prints the measured boot time, which must be well under it.
- **Restart Policy:** On Failure, max retries `5`
- The builder stays the Dockerfile, which Railway detects without configuration.

New services, such as the F8 cron jobs, can't use `railway.json` at all.

### A5. Dress rehearsal on a copy of today's data (laptop, recommended Dec 26-27)

This proves that the real data passes every check and tells you the real timings. The production copy lands on your laptop; delete it afterwards (the last command).

Take a consistent copy while the site runs. In the **Railway shell** (after the setup lines; here they print `DATABASE_URL is MISSING`, which is expected before B2):

```sh
python -c 'import sqlite3; s = sqlite3.connect("file:/data/db.sqlite3?mode=ro", uri=True); d = sqlite3.connect("/data/rehearsal-copy.sqlite3"); s.backup(d); d.close(); print("ok")'
exit
```

Then on the **laptop**:

```sh
railway service files --service "$WEB" download /data/rehearsal-copy.sqlite3 ./prod-copy.sqlite3 \
  || railway ssh --service "$WEB" -- base64 /data/rehearsal-copy.sqlite3 | base64 -d > ./prod-copy.sqlite3
sqlite3 ./prod-copy.sqlite3 'PRAGMA integrity_check'    # must print ok
railway ssh --service "$WEB" -- rm /data/rehearsal-copy.sqlite3

# Local Postgres, then a fresh empty database for the rehearsal
docker compose up -d
docker compose exec db createdb -U aptora aptora_rehearsal

# Run the whole runbook locally (needs backend/.venv, a frontend build and collectstatic)
(cd frontend && npm ci && npm run build)
(cd backend && DJANGO_DEBUG=1 .venv/bin/python manage.py collectstatic --noinput -v0)
PYTHON=backend/.venv/bin/python sh scripts/rehearse_cutover.sh ./prod-copy.sqlite3 \
  postgres://aptora:aptora@127.0.0.1:55432/aptora_rehearsal

# Afterwards
docker compose exec db dropdb -U aptora aptora_rehearsal
rm ./prod-copy.sqlite3
```

The rehearsal must end with `Done.`. It stops at the first failed step with a `FAIL` line. You should see `Rows match`, `Sequence check OK` and two `booted in Ns` lines. The second boot (with the loaders and importers) must be well under the 300 s healthcheck timeout; tell me if it's over 120 s. If preflight lists problems, stop and send me the output. Nothing about production has changed at that point.

### A6. Pick the window

Pick a quiet hour, for example **Dec 28, 6:00-7:00 AM ET**. Visitors see the maintenance page for about 15-30 minutes (see the timing table).

---

## Part B. Cutover day

Run the go/no-go checks (section E) first.

### B1. Last checks (laptop)

```sh
railway service status --service "$WEB"        # web is running main
railway service status --service "$PG"         # Postgres is running
sh scripts/cutover_smoke.sh "$SITE"             # today's site answers (the /login and learning checks fail on main: expected)
```

### B2. Freeze writes: deploy the new code in hold mode (laptop)

Set the variables without deploying:

```sh
railway variable set CUTOVER_HOLD=1 --service "$WEB" --skip-deploys
railway variable set 'DATABASE_URL=${{Postgres.DATABASE_URL}}' --service "$WEB" --skip-deploys
railway variable set "KNOWLEDGE_SEED_SINCE=<go-live time with offset, e.g. 2026-12-28T09:00:00-05:00>" --service "$WEB" --skip-deploys
```

`KNOWLEDGE_SEED_SINCE` is explained in B6c. Set it here so the B2 deploy picks it up. Leave that line out if Rahbe wants seeding off for now.

The single quotes matter: Railway resolves `${{Postgres.DATABASE_URL}}`, not your shell. If the database service isn't named `Postgres`, use its name.

Then switch the web service to the `production` branch. This starts the deploy:

```sh
railway service source connect --repo RahbeA/aptora-prep --branch production --service "$WEB"
```

If no new deployment appears within a minute, start it: `railway redeploy --service "$WEB" --from-source -y`. Watch it in the dashboard: **Deployments** shows Building, then Deploying, then Active. The build takes a few minutes while the old site stays up. Downtime starts when the old container stops.

When it's Active:

```sh
curl -s -o /dev/null -w '%{http_code}\n' "$SITE/"          # 503  (maintenance page)
curl -s -o /dev/null -w '%{http_code}\n' "$SITE/healthz"   # 200
curl -s "$SITE/api/status/"                                 # {"maintenance": true, ...}
```

If `/` still returns 200 with the old page, the new deploy isn't live yet. Wait and check again.

### B3. Load SQLite into Postgres (Railway shell)

```sh
railway ssh --service "$WEB"
```

Inside the Railway shell, after the setup lines from section 1:

```sh
echo "$SQLITE_PATH"; ls -l /data/                        # expect /data/db.sqlite3
cd /app
nohup sh -c 'sh scripts/sqlite_to_postgres.sh /data/db.sqlite3 "$DATABASE_URL" /data/cutover; echo "exit code $?"' > /data/cutover-load.log 2>&1 &
tail -f /data/cutover-load.log                           # Ctrl-C stops watching, not the load
```

The load runs in the background (`nohup … &`), so a dropped connection or a closed laptop lid doesn't kill it halfway. If the shell drops, open a new one (setup lines first) and run `tail -f /data/cutover-load.log` again. (`railway ssh --session` gives a tmux session instead, but it installs tmux in the container first, which may not work in this image; `nohup` needs nothing.) Wait for the `exit code` line, then:

```sh
grep -E "sha256|Preflight|Installed|Rows match|Sequence check|Error|problem|exit code" /data/cutover-load.log
```

If the load fails partway, the Postgres database holds part of the data. Empty it first ("Start the load again", section C), then run this step again.

The load must end with `exit code 0` and show:
- `Preflight OK`;
- `Installed N object(s)`;
- `Rows match: ... compared field by field`;
- `Sequence check OK`.

What the script does:
1. Takes a read-only snapshot of `/data/db.sqlite3` into `/data/cutover/source-snapshot.sqlite3` and prints its sha256.
2. Migrates a copy of the snapshot to the new schema.
3. Runs preflight.
4. Dumps the data with microsecond timestamps.
5. Refuses if Postgres isn't empty.
6. Migrates Postgres and loads the data.
7. Resets the id sequences.
8. Compares every row of every table, field by field, and checks every sequence.

If anything fails, it's a **no-go**: go to section C. If preflight lists problems, send them to me. Don't edit production data by hand.

### B4. Take the backups and the waitlist export (Railway shell, then laptop)

The export comes from the new code, deployed in B2, so it uses the new formula guard. That's what makes the CSV re-import exactly (F2 #13).

In the **Railway shell** (setup lines first): export from the SQLite copy and from Postgres. The two files must be identical.

```sh
DJANGO_DEBUG=1 DATABASE_URL= SQLITE_PATH=/data/cutover/migrated-copy.sqlite3 python manage.py export_waitlist_csv /data/cutover/waitlist-from-sqlite.csv
python manage.py export_waitlist_csv /data/cutover/waitlist-from-postgres.csv
cmp /data/cutover/waitlist-from-sqlite.csv /data/cutover/waitlist-from-postgres.csv && echo "WAITLIST CSV IDENTICAL"
sha256sum /data/cutover/source-snapshot.sqlite3
exit
```

On the **laptop**: download the offline copies. Keep them somewhere private and backed up, because they contain signups' emails.

```sh
mkdir -p ~/aptora-cutover-2026-12-28 && cd ~/aptora-cutover-2026-12-28
for f in cutover/source-snapshot.sqlite3 cutover/dump.json_exact cutover/waitlist-from-postgres.csv cutover-load.log; do
  railway service files --service "$WEB" download "/data/$f" "./$(basename "$f")" \
    || railway ssh --service "$WEB" -- base64 "/data/$f" | base64 -d > "./$(basename "$f")"
done
shasum -a 256 source-snapshot.sqlite3      # must equal the sha256 printed in B3 and above
cd -
```

These copies hold signups' emails and users' password hashes. The copies on the volume are deleted in B9, once you've checked these.

### B5. Start the app normally, still in maintenance (Railway shell, then laptop)

In the **Railway shell** (setup lines first), turn on the database maintenance switch. It keeps the site down after `CUTOVER_HOLD` is switched off:

```sh
python manage.py maintenance on --until "7:00 AM ET" --message "We are moving to a new database. Back in a few minutes."
exit
```

It must print `Console maintenance is ON`.

On the **laptop**, switch the hold off and redeploy once. The start script then runs:
- `migrate` (nothing new);
- the cache table;
- the content loaders (`load_content --skip-drafts`, `load_act_forms`, `load_act_diagnostic`, `load_sat_diagnostic`);
- the course-map importers (`import_course_map`, `import_video_manifest`), then `load_course_drafts` (the 211 draft lessons, which need the course map; they load as drafts), then `apply_skill_crosswalk`.

You're approving that run here. `variable delete` has no `--skip-deploys` and every deploy restarts the site, so set the variable to `0` instead of deleting it:

```sh
railway variable set CUTOVER_HOLD=0 --service "$WEB" --skip-deploys
railway redeploy --service "$WEB" -y
```

If the redeploy still serves the hold page (`/admin/login/` returns 503 below), deploy the staged change from the dashboard (**Deploy** button), or run `railway redeploy --service "$WEB" --from-source -y`.

When the deploy is Active:

```sh
curl -s -o /dev/null -w '%{http_code}\n' "$SITE/"             # 503 (console maintenance)
curl -s -o /dev/null -w '%{http_code}\n' "$SITE/admin/login/" # 200
railway logs --service "$WEB" --deployment --lines 300 | grep -E "STARTUP WARNING|Error" || echo "no startup warnings"
```

A `STARTUP WARNING` means a content step failed. The site still started with the content it had. Send me the lines; it isn't a no-go for the database move.

### B6. Checks while still in maintenance (Railway shell, browser)

In a new **Railway shell** (setup lines first):

```sh
python manage.py pg_verify_cutover --sqlite /data/cutover/migrated-copy.sqlite3 --app waitlist --app actillion --app auth
```

It must print `Rows match` and `Sequence check OK`. Only these three apps are checked, because the content loaders have now added rows that were never in SQLite.

Then print the row counts to compare with the admin:

```sh
python manage.py shell -c 'from django.apps import apps; [print(f"{m._meta.label:40} {m.objects.count()}") for app in ("waitlist", "actillion", "auth") for m in apps.get_app_config(app).get_models()]'
```

In the browser, sign in to `$SITE/admin/` with your usual admin account (sessions were reset). Then check:
- the waitlist count in the admin matches `waitlist.WaitlistSignup` above;
- the newest signups look right;
- Actillion puzzles, plays and players are there.

Optional, in the same Railway shell: create your ops console account. It prompts for a password, and you set up 2FA at first sign-in.

```sh
python manage.py create_owner you@yourdomain.com --name "Rahbe"
```

**Close app sign-ups until launch. Approved by Rahbe 2026-12-18.** Same shell, before going live:

```sh
python manage.py shell -c 'from django.core.cache import cache; from ops.models import SiteConfig as S; c = S.objects.get(pk=1); c.signups_open = False; c.save(); cache.delete("ops:config"); print("signups_open", c.signups_open)'
```

It must print `signups_open False`. What it changes:
- **Closed:** new accounts at `/app` (email sign-up and first-time Google sign-in). Both answer "New sign-ups are paused right now."
- **Still open:** the waitlist form on `/`, Actillion, and signing in to existing accounts, including `/admin` and `/ops`.
- It's the same switch as **New sign-ups** in `/ops` → Control, so either place shows and changes it. B7 checks that it's closed. Section F reopens it on Jan 15.

### B6a. Profile check: no user without a profile (Railway shell)

Since F6, student and parent pages admit only accounts with a profile (`config/permissions.py`). An account with no profile gets 403 everywhere in `/app` and `/parent`. Admin accounts are expected to have none: `main` had no profiles at all, so its admin users arrive without one, and ops console owners (`create_owner`) never get one.

1. In the **Railway shell** (setup lines first), list the accounts with no profile that aren't staff, superusers or ops admins:

   ```sh
   python manage.py shell -c 'from django.contrib.auth import get_user_model; qs = get_user_model().objects.filter(profile__isnull=True).order_by("pk"); people = qs.filter(is_staff=False, is_superuser=False, admin_account__isnull=True); [print(f"id={u.pk} staff={u.is_staff} superuser={u.is_superuser} active={u.is_active} joined={u.date_joined:%Y-%m-%d}") for u in people]; print(f"Users without a profile: {qs.count()} (staff, superusers and ops admins are expected). Anyone else: {people.count()}")'
   ```

2. **Success:** the last line ends with `Anyone else: 0`. The first number is only your admin accounts.

3. **If it lists anyone:** look each id up in `$SITE/admin/` → Users.
   - A real student: give them a student profile. The new profile has no birth month or terms acceptance, so the app asks for them (`needs_details`).

     ```sh
     python manage.py shell -c 'from accounts.models import Profile; p = Profile.objects.create(user_id=<id>, role="student"); print(p)'
     ```

     Use `role="parent"` for a parent. Then run step 1 again until it ends with `Anyone else: 0`.
   - A test or unknown account: untick **Active** on it in the admin. Don't delete it during the cutover.

   Neither case is a reason to roll back. Tell me what you found.

### B6b. Rebuild knowledge with `knowledge_backfill` (Railway shell)

Run it after this deploy, and again after any later deploy that changes the BKT parameters, the update rule or the question-to-skill mapping, so each student's knowledge matches the questions' course-map skills (`apply_skill_crosswalk` re-tags them in B5). On the first cutover there are no students yet, so it reports 0; run it anyway, so the job is recorded.

1. In the **Railway shell** (setup lines first), preview it. It writes nothing:

   ```sh
   python manage.py knowledge_backfill --dry-run
   ```

   It prints `Would replay N answers and M game events for K students (S skill rows).`

2. Run it:

   ```sh
   python manage.py knowledge_backfill --yes --triggered-by cutover
   ```

   **Success:** it prints `Replayed N answers and M game events for K students (S skill rows).` with the same N and K as the preview, and no traceback. Each student is rebuilt in their own transaction; only that student's own answers wait, usually well under a second.

3. Check the recorded run:

   ```sh
   python manage.py shell -c 'from ops.models import JobRun; r = JobRun.objects.filter(job="knowledge_backfill").latest("started_at"); print("ok", r.ok, "finished", r.finished_at is not None, "students", r.sent, "|", r.output)'
   ```

   It must print `ok True finished True`, the student count and the same summary line.

**If it fails:** it records `ok False` with the error and raises. The site keeps working: students rebuilt before the error keep their new knowledge, the rest keep what they had. Send me the error. Running it again is safe: it gives the same result every time.

### B6c. Diagnostic-seeded starting levels: `KNOWLEDGE_SEED_SINCE` (set in B2)

This setting turns on starting skill levels from the ACT diagnostic (`docs/knowledge-model.md`, section 4a). Only diagnostics submitted at or after it seed. While it's unset, seeding is off.

**Recommendation:** set it to the time this release goes live, and don't run an extra backfill for it:
- Existing students' estimates don't move without new activity. Their older diagnostics never seed, and `knowledge_backfill` gives them the same rows as before.
- New diagnostics seed from then on.

B6b's `knowledge_backfill` still runs as written. On the first cutover there are no students yet, so it changes nothing. Later, with the setting at the deploy time, a backfill also leaves existing students as they were, because their diagnostics predate it.

To seed existing students as well, set an earlier time and run `knowledge_backfill` (B6b). Their scores will move once. This is Rahbe's decision.

**It's set in B2,** with the other variables and `--skip-deploys`, so the B2 deploy starts with it. Don't redeploy during maintenance just for this.

**Changing it later needs a redeploy.** The value is read when the app starts, so a value set with `--skip-deploys` waits for the next deploy or restart. Outside the cutover, setting it without `--skip-deploys` redeploys at once.

The value must be an ISO date and time **with an offset**:
- for example `2026-12-28T09:00:00-05:00` (Eastern), or `2026-12-28T14:00:00Z`;
- a date alone, a time with no offset, or an impossible date logs a warning and leaves seeding off.

Check it in the **Railway shell**:

```sh
python manage.py shell -c 'from knowledge.seed import seed_since; print("seeding from", seed_since())'
```

It prints the time, or `None` (off). This reads the **service variables** in a new process. It isn't what the running web process loaded. They match once the deploy that followed the change is Active, as the B2 deploy is by now.

### B7. Go live (Railway shell, laptop)

**This is the point of no return.** From `maintenance off`, people write to Postgres only. You can still go back to SQLite within **30 minutes** (section C, "After go-live"), losing what's listed there. After 30 minutes, fix forward.

Note the time. In the **Railway shell** (still in `/app/backend`):

```sh
python manage.py maintenance off
exit
```

On the **laptop**:

```sh
sleep 15     # the site config is cached for 10 seconds
sh scripts/cutover_smoke.sh "$SITE" --signup "you+cutover-check@yourdomain.com" --signups closed
```

Every line must say `PASS`, including `app sign-ups are closed`. If that line fails, run the B6 sign-up step again. The check posts an empty sign-up form, which never creates an account. Then in a browser:
- the waitlist page loads;
- play today's Actillion: the number is the one you expect, a round accepts an answer, and the leaderboard and Friends board still show history;
- sign in at `/admin/`;
- delete the `you+cutover-check@...` signup from **Waitlist signups**.

### B8. Proxy check (laptop, Railway shell)

This confirms that Railway's edge appends the real client IP, so nobody can dodge throttles with a forged `X-Forwarded-For`:

On the **laptop**:

```sh
sh scripts/cutover_smoke.sh "$SITE" --xff-probe
```

Then in the **Railway shell** (setup lines first):

```sh
python manage.py shell -c 'from ops.models import AuditEvent as A; print(A.objects.filter(action="admin.sign_in_failed", actor_label="xff-probe@example.invalid").latest("at").ip)'
```

The printed address must be **your own public IP**. Your router's status page, or searching "what is my IP", shows it.
- If it prints `1.2.3.4`, the edge didn't add a hop and throttles can be spoofed. Tell me. It doesn't block the cutover.
- If Cloudflare is in front (A4), `NUM_PROXIES` must be 2. Setting it to 1 would make it print a Cloudflare address.

### B9. Tidy up (Railway shell, laptop)

Once the B4 downloads are on your laptop and their sha256 matched, delete the cutover files from the production volume. They hold signups' emails and users' password hashes. In the **Railway shell**:

```sh
rm -rf /data/cutover /data/cutover-load.log && ls /data      # only db.sqlite3 is left
```

`CUTOVER_HOLD=0` is harmless. Delete it with your next planned deploy, because every `variable delete` starts a deploy:

```sh
railway variable list --service "$WEB" --kv | cut -d= -f1 | grep -E '^(CUTOVER_HOLD|MAINTENANCE_MODE)$' || echo "clean"
```

`MAINTENANCE_MODE` must not be set. Keep `SQLITE_PATH` and the `/data` volume until part F.

---

## C. Rollback

**Before go-live (B2-B6).** Nobody has written to Postgres, and SQLite has been frozen since B2. Rolling back loses nothing.

1. On the **laptop**, put `main` back:

   ```sh
   railway service source connect --repo RahbeA/aptora-prep --branch main --service "$WEB"
   ```

   This rebuilds `main`. That's a few minutes, while the hold page keeps showing. If no deployment starts, run `railway redeploy --service "$WEB" --from-source -y`. For something faster, use the dashboard: **Deployments**, then the last deployment from before B2, then **⋮ → Redeploy**. Then still run the command above, so the next push deploys `main`.
2. `main` ignores `DATABASE_URL`, `CUTOVER_HOLD` and the maintenance switch, and reads `/data/db.sqlite3`. Once `main` is up, delete the cutover variables, so the next attempt starts clean. Each delete restarts the site for a few seconds:

   ```sh
   railway variable delete CUTOVER_HOLD --service "$WEB"
   railway variable delete DATABASE_URL --service "$WEB"
   ```
3. Run `sh scripts/cutover_smoke.sh "$SITE"`. Expect the waitlist page and Actillion to pass; the `/login` and learning checks don't exist on `main`.
4. Send me `/data/cutover-load.log`. Before the next attempt, empty the Postgres database (see "Start the load again").

**After go-live (B7 on): only within 30 minutes of `maintenance off`.** After that, fix forward. Everything written since B7 exists only in Postgres, and `main` can't read it or import it:
- new waitlist signups;
- new Actillion players, plays, rounds, answer counts and friendships (players lose today's progress and new players their invite codes);
- any `/app` accounts (only if sign-ups were open) and their activity;
- ops console data: the owner account from B6, audit log, site settings;
- content the B5 loaders and importers added (`main` doesn't use it).

If you still must go back:
1. Put the site in maintenance. In the Railway shell (setup lines first): `python manage.py maintenance on`. It takes effect within 10 seconds, with no deploy.
2. Save the signups. In the same shell, export the whole waitlist from Postgres (the rows newer than B4's export are the new ones), then download it (section 1, "Copying a file to the laptop"):

   ```sh
   python manage.py export_waitlist_csv /data/waitlist-after-golive.csv
   ```
3. Do the steps "Before go-live" above.
4. Tell me. Those signups are re-added after the next attempt, from that CSV. `main` has no importer, so don't add them by hand on `main`.

### Start the load again

Only use this on the new database. It deletes everything in it. After B7, only after a rollback with the signups saved (section C, "After go-live", step 2).

In the dashboard, the simplest way is to delete the Postgres service and repeat A1 and A2. That gives a new, empty database, and the reference variable follows the name. Or, on the **laptop**:

```sh
railway connect "$PG"
```

Then at the `railway=#` prompt:

```sql
DROP SCHEMA public CASCADE; CREATE SCHEMA public;
\q
```

Then repeat B3.

---

## D. Backups

### D1. Railway daily backups (set up in A2)

- **Where:** Postgres service → **Backups**. Daily backups are kept 6 days, weekly 27 days, monthly 89 days.
- **Check after the first night:** a backup dated Dec 29 shows in the list.
- **Restoring:** click **Restore** on a backup. Railway creates a new volume from it and mounts it in place of the current one; the old volume stays in the project, unmounted. Review the staged change, then **Deploy**.
- **Safer for a drill:** **⋮ → Restore into new service**. This creates a separate copy, and production is untouched.
- Backups can only be restored inside the same project and environment. Deleting the volume deletes its backups.

### D2. Your own off-Railway copy (laptop, monthly or before risky changes)

Your `pg_dump` major version must be the same as or newer than the server's (A1). With Homebrew, install the matching version: `brew install postgresql@16`, or `@17`, and so on.

```sh
railway variable list --service "$PG" --kv | grep '^DATABASE_PUBLIC_URL=' | cut -d= -f2- > ~/.aptora-pg-url   # private file
chmod 600 ~/.aptora-pg-url
pg_dump --format=custom --no-owner --no-acl --file ~/aptora-$(date +%F).dump "$(cat ~/.aptora-pg-url)"
```

`DATABASE_PUBLIC_URL` exists only if the Postgres service has TCP proxy enabled. If it doesn't, use `railway connect "$PG"` for a shell, or turn the TCP proxy on in the Postgres **Settings → Networking**.

### D3. Restore drill (laptop, once after the cutover, then monthly)

This proves that a backup restores into a working app. It needs a local empty database and the backend virtualenv.

```sh
docker compose up -d
docker compose exec db createdb -U aptora aptora_restore_drill
PYTHON=backend/.venv/bin/python sh scripts/restore_drill.sh "$(cat ~/.aptora-pg-url)" \
  postgres://aptora:aptora@127.0.0.1:55432/aptora_restore_drill
docker compose exec db dropdb -U aptora aptora_restore_drill
```

It must end with `Restore drill passed`. The script:
1. dumps the database;
2. restores it into the empty local database;
3. compares every table's row count;
4. boots the app with `DEBUG` off on the restored copy;
5. checks `/healthz`, `/api/status/`, Actillion and `/`.

`pg_dump` only reads production. Everything else happens on your laptop.

---

## E. Go / no-go

**Go only if all of these are true at B1:**
- [ ] A5 dress rehearsal on a copy taken within the last 2 days ended in `Done.` with no FAIL.
- [ ] Postgres exists (A1), and daily backups are on (A2).
- [ ] The manual volume backup of the web service exists (A2).
- [ ] Variables are checked: `SITE_URL` is right and `NUM_PROXIES` is set (A4). The healthcheck (300 s) and restart policy are copied into the dashboard (A4b).
- [ ] A5's second boot took well under 300 s.
- [ ] `git ls-remote origin refs/heads/production` shows the approved SHA, which includes #34 (A3).
- [ ] You have 60 minutes without interruptions, and the Railway CLI is logged in (`railway whoami`).

**Stop and roll back (C) if any of these happen:**
- The B2 deploy doesn't become Active within 15 minutes, or `/` doesn't return 503.
- The B5 deploy fails its healthcheck (300 s).
- B3 doesn't end with `exit code 0`, `Rows match` and `Sequence check OK`.
- In B4, the two CSVs differ, or the sha256 values differ.
- B5 `migrate` fails (the deploy crashes and restarts).
- B6 `pg_verify_cutover` doesn't pass.
- B7 has any `FAIL`, or the admin waitlist count is wrong, noticed within 30 minutes of `maintenance off`. After that, fix forward.

**Not a reason to roll back (tell me afterwards):** a `STARTUP WARNING` from a content step, accounts found by the B6a profile check, a failed B6b `knowledge_backfill`, or the B8 proxy check printing the wrong address.

---

## F. After the cutover

| When | What |
|---|---|
| Dec 28, evening | Railway → web service → **Deployments** shows no restarts. `/ops` → Errors is empty or explained. |
| Dec 29 | A daily backup is listed on the Postgres service (D1). Run the restore drill (D3). |
| Until Jan 15 | Merges into `course-ui` don't reach production. To update production, move the `production` branch on purpose, then check the deploy: `git push origin <approved-commit>:refs/heads/production`. |
| Jan 15 (launch), first | **Reopen app sign-ups.** In `/ops` → Control, turn **New sign-ups** on. Or, in the Railway shell (setup lines from runbook §1 first): `python manage.py shell -c 'from django.core.cache import cache; from ops.models import SiteConfig as S; c = S.objects.get(pk=1); c.signups_open = True; c.save(); cache.delete("ops:config"); print("signups_open", c.signups_open)'`, which must print `signups_open True`. Check from the laptop: `sh scripts/cutover_smoke.sh "$SITE" --signups open` must show `PASS  app sign-ups are open`. Then create a real account at `/app` to be sure. |
| Jan 15 (launch) | After merging `course-ui` into `main`, point the service back at `main`: `railway service source connect --repo RahbeA/aptora-prep --branch main --service "$WEB"`. |
| From Jan 5, if stable | Remove `SQLITE_PATH`. Keep the offline copy from B4. Then detach and delete the `/data` volume. Deleting it also deletes its backups, so download one more copy first (`railway service files --service "$WEB" download /data/db.sqlite3 ./db-final.sqlite3`). |

---

## G. Expected durations

These are local rehearsal timings on a production-shaped copy (1,500 signups, about 16,000 rows in total). Railway build times are estimates. A5 prints the real timings with your data.

| Step | Site state | Local rehearsal | Expect on Railway |
|---|---|---|---|
| A1-A5 (days before) | up | - | 1-2 h in total |
| B2 build | up (old code) | - | 3-8 min |
| B2 swap to hold mode | **down from here** | 2 s | 1-2 min |
| B3 load (snapshot, migrate, preflight, dump, load, verify) | down | 15-20 s (first run with a cold start: about 2 min) | 1-4 min |
| B4 CSV export and downloads | down | 1 s | 2-5 min |
| B5 redeploy (migrate, content loaders, importers) | down | 15 s boot (loaders and importers) | 2-6 min |
| B6 checks | down | 1 s | 5 min |
| B7 go live and smoke test | **up** | 12 s | 5 min |
| **Total downtime** | | | **about 15-30 min** |

---

## What the rehearsal showed (Dec 18)

The rehearsal used `scripts/seed_prod_shaped_sqlite.py`, which runs `main` at `5beb1cd`. It built:
- 1,500 waitlist signups with attribution, formula-like names, Unicode, emoji and 270-character referrers;
- 30 days of real Actillion play through the game engine: 402 players, 760 plays, 5,320 rounds, answer counts, rejected texts, friends and daily snapshots;
- a calendar 21 days ahead;
- admin users with a deleted-id gap;
- admin sessions.

Then `scripts/rehearse_cutover.sh` ran sections B2-B7 against an empty Postgres 16. The restore drill ran against the result. All passed:
- 80 tables and 15,906 rows were identical field by field;
- the sequences were right, and a new signup got id 1501;
- the user id gap was kept;
- the waitlist CSV exports were identical;
- the hold page served without database access;
- Actillion accepted a new play;
- the restored copy booted.

Fixed on the way. Each would have failed or quietly damaged the real cutover:
1. **The old script couldn't read production's database.** It ran the new code's `pg_preflight` and `dumpdata` directly on `main`'s schema, and they stopped at `no such table: accounts_profile`. It now migrates a copy of the snapshot first.
2. **`dumpdata` cut every timestamp to milliseconds.** That covered signups' `created_at`, which orders the Founding 100, and Actillion play times. The dump now uses a microsecond-exact JSON format (`json_exact`).
3. **`--natural-primary` renumbered users** whenever ids had gaps. It's no longer used.
4. **No cache table in Postgres after the load.** The new code uses a database cache, so the maintenance switch and every throttled request would have errored. The load now creates it.
5. **There was no way to freeze writes,** because `main` has no maintenance mode. That's why the `CUTOVER_HOLD` deploy exists.
6. **The old verify only compared row counts and wrote a probe signup into production.** It now compares every row field by field, checks every sequence, and is read-only.
7. **A content-loader error would have crash-looped production** (`start.sh` runs with `set -e`). Content steps now log a `STARTUP WARNING` and the site starts.
8. **The proxy probe never reached the audit log.** Auth endpoints check CSRF even when you're signed out, so a bare POST was refused. The smoke script now fetches a CSRF token first, as the app does, and fails loudly if the probe is refused.
9. **The healthcheck window was 60 s,** but the start script runs the loaders and importers before the server listens, and the old container is already gone. It's now 300 s (`railway.json` and A4b), and the rehearsal prints the boot time.
