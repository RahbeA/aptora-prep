# Scheduled jobs (Railway cron)

Two Railway cron services run the scheduled jobs. Both use the same repo and image as the web service, with a
different start command. Rahbe sets them up in the Railway dashboard. Nothing in this repo creates them.

| Service | Start command | Cron schedule (UTC) | Eastern time | What it runs |
|---|---|---|---|---|
| `cron-actillion` | `sh /app/deploy/cron.sh actillion` | `15 5 * * *` | 00:15 EST / 01:15 EDT | `actillion_nightly`, then `actillion_generate --days 21` |
| `cron-digests` | `sh /app/deploy/cron.sh digests` | `0 23 * * *` | 18:00 EST / 19:00 EDT | `send_digests` |

Railway runs cron schedules in **UTC**. Both times fall on the same Eastern date all year round:
- **Actillion** runs just after midnight ET. It freezes yesterday's results and keeps 21 days of puzzles scheduled from today.
- **Digests** run in the early evening ET. On Sundays they send the weekly reports, on the 1st the monthly ones, and the streak alerts every day.

## What each job does, and why running it twice is safe

- **`send_digests`** records every email in `DigestLog`, which has a unique row per (user, kind, period), *before* sending it. A second run the same day, a Railway retry, or **Run send_digests now** in `/ops` → Control sends nothing new. Each run is also logged as a `JobRun` with the number sent. `/ops` → Control shows the latest cron run as **last scheduled** run (`triggered_by = schedule`), next to any runs started from the console.
  - It's at-most-once: if the email provider fails for a message, that message isn't retried. The failure is logged as an email error in the ops console.
- **`actillion_nightly`** freezes each finished day once (one `DailySnapshot` per puzzle) and learns answer priors from it. It also warns in the log if fewer than 14 days are scheduled.
- **`actillion_generate --days 21`** creates puzzles only for days that have none, from today through 20 days ahead. Run daily, the calendar always shows 21 days ahead.
  - When the approved English/Science prompt pool runs short, it drafts new prompts with Claude, at most 12 a run. Drafts wait for approval in the admin.
  - Without `ANTHROPIC_API_KEY` it just schedules, using math templates for any slot that has no approved prompt.

`deploy/cron.sh` adds three guards:
- It **never migrates**. If the database has unapplied migrations (the web service hasn't finished deploying new code), it stops with `CRON ERROR` and exit code 1. The next day's run picks up.
- With `CUTOVER_HOLD=1` it does nothing (see `docs/cutover-runbook.md`).
- `actillion_generate` still runs when `actillion_nightly` fails, because an unscheduled day is worse than a late snapshot. The run is then marked failed.

The tests are in `backend/config/tests_scheduled_jobs.py`:
- a digest run on a Sunday that's also the 1st sends 4 emails, and a second run sends 0;
- five nights of cron runs keep 21 days scheduled, and a rerun the same night changes nothing;
- the script's guards.

## Setting it up (Railway dashboard, once, after the cutover)

**Do this after step A4b of the cutover runbook,** that is, after the web service's health check is set in the dashboard rather than in `railway.json`:
- The repo's `railway.json` sets `healthcheckPath: /healthz` for every service built from this repo.
- A cron container doesn't serve HTTP, so while Railway still reads that file (until 2027-01-01), a cron deploy can fail its health check.
- If you set them up before then and the deploy shows **Healthcheck failed**, that's the reason. Wait until Jan 1, or remove `railway.json` after A4b.

For each row of the table above:

1. Open the project and choose **+ New → GitHub Repo → `RahbeA/aptora-prep`**. Name the new service (`cron-actillion` or `cron-digests`).
2. **Settings → Source:** set the branch to the same one as the web service (`production` from Dec 28).
3. **Settings → Deploy:**
   - **Custom Start Command:** the start command from the table.
   - **Cron Schedule:** the schedule from the table.
   - **Healthcheck Path:** empty.
   - **Restart Policy:** Never. The job exits when it's done; a failed run waits for the next day, which is safe because every job can run twice.
4. **Variables:** add references to the web service's variables, so the secrets aren't copied:
   - `DATABASE_URL` = `${{Postgres.DATABASE_URL}}`
   - `DJANGO_SECRET_KEY` = `${{web.DJANGO_SECRET_KEY}}`
   - `DJANGO_ALLOWED_HOSTS` = `${{web.DJANGO_ALLOWED_HOSTS}}`
   - `SITE_URL` = `${{web.SITE_URL}}`
   - **Digests only:** `RESEND_API_KEY` = `${{web.RESEND_API_KEY}}` and `DEFAULT_FROM_EMAIL` = `${{web.DEFAULT_FROM_EMAIL}}`.
   - **Actillion only, optional:** `ANTHROPIC_API_KEY` = `${{web.ANTHROPIC_API_KEY}}`, for prompt drafts.

   Replace `web` with the web service's real name. Don't add `CUTOVER_HOLD`, `MAINTENANCE_MODE` or `SQLITE_PATH`.
5. **Deploy.** The service builds and then waits for its schedule.

### Check it works

The first time, run each job by hand instead of waiting for the schedule. Go to the cron service, open **Deployments**, select the latest deployment, then **⋮ → Run now** (if your Railway plan shows it). Or wait one night. Then:

- **Logs:**
  - `cron-actillion` ends with `Scheduled N new day(s). 21 day(s) ready from today.`
  - `cron-digests` ends with `Sent N email(s).`
  - No line starts with `CRON ERROR`.
- **`/ops` → Control** shows the run under `send_digests` as the last scheduled run.
- **Run it again** (Run now, or the same command in a Railway shell on the web service):
  - digests prints `Sent 0 email(s).`;
  - actillion prints `Scheduled 0 new day(s). 21 day(s) ready from today.`

From a Railway shell on the web service, you can always run a job by hand. These are the same commands, and they're safe at any time:

```sh
cd /app/backend
python manage.py send_digests --dry-run            # what would go out today, sends nothing
python manage.py send_digests --triggered-by manual
python manage.py actillion_nightly
python manage.py actillion_generate --days 21
```

## Cost

Railway bills a cron service only while it runs: a few seconds to a minute a day each. That's the same
Railway plan, not a new paid service.
