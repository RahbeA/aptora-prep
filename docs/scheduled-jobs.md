# Scheduled jobs (Railway cron)

Two Railway cron services run the scheduled jobs. Both use the same repo and image as the web service, with a
different start command. Rahbe sets them up in the Railway dashboard. Nothing in this repo creates them.

| Service | Start command | Cron schedule (UTC) | Eastern time | What it runs |
|---|---|---|---|---|
| `cron-actillion` | `sh /app/deploy/cron.sh actillion` | `15 5 * * *` | 00:15 EST / 01:15 EDT | `actillion_nightly`, then `actillion_generate --days 21` |
| `cron-digests` | `sh /app/deploy/cron.sh digests` | `0 23 * * *` | 18:00 EST / 19:00 EDT | `send_digests` |

Railway runs cron schedules in **UTC**. Both times fall on the same Eastern date all year round:
- **Actillion** runs just after midnight ET. It freezes yesterday's results and keeps 21 days of puzzles scheduled from today.
- **Digests** run in the early evening ET. On Sundays they send the weekly reports, on the 1st the monthly ones, and the streak alerts every day. Each kind has a short catch-up window (below), so one bad day loses nothing.

## What each job does, and why running it twice is safe

- **`send_digests`** records every email in `DigestLog`, which has a unique row per (user, kind, period), *before* sending it. A second run the same day, a Railway retry, or **Run send_digests now** in `/ops` → Control sends nothing new. Each run is also logged as a `JobRun` with the number sent. `/ops` → Control shows the latest cron run as **last scheduled** run (`triggered_by = schedule`), next to any runs started from the console.
  - An email that doesn't go out (the provider fails or refuses it) releases its `DigestLog` row, so a later run in its catch-up window tries it again. The run is then marked **failed**: its `JobRun` has `ok = False` and lists the emails that didn't go out, and the command exits non-zero, so `/ops` and the Railway logs both show it.
  - **Catch-up windows.** An email that is still unclaimed is sent by any run inside its window, and never twice:

    | Email | Due | Caught up on |
    |---|---|---|
    | Weekly report and student weekly (Monday to Sunday) | Sunday | the Monday after |
    | Monthly report (last month) | the 1st | the 2nd and 3rd |
    | Streak alert (no study for 2 full days) | a 3-day gap | a 4-day gap |

    So if every send fails on a Sunday, Monday's run sends that week's reports. Monday's catch-up uses the same week and the same figures (it reports up to Sunday), so the email is the same one Sunday would have sent.
  - With email switched off in `/ops` → Control, the run claims nothing and records "Email is off" in its `JobRun`. Nothing is lost: once email is back on, a run inside the window sends whatever is still due.
  - If email is switched off partway through a run, the emails that hadn't gone out release their claims and the `JobRun` records "Email is off" for them. That run is not marked failed, and a later run inside the window sends them.
  - A report that can't be built (an error while writing its text) releases its claim and marks the run failed, so the next run in the window tries it again.
  - **A kill switch held across the whole catch-up window drops those emails.** They are not sent later. The windows are Sunday and Monday for weekly reports and student weekly emails, the 1st to the 3rd for monthly reports, and the 3-day and 4-day gaps for streak alerts.
  - **Timing:** the Sunday weekly report covers Monday to Sunday and goes out at 18:00 or 19:00 ET. Study later that Sunday evening isn't in any weekly report (the next one starts on Monday); it still counts everywhere else. To catch the whole Sunday, use the schedule `55 3 * * *` (22:55 EST / 23:55 EDT, still Sunday in ET), at the cost of reports arriving late at night.
- **`actillion_nightly`** freezes each finished day once (one `DailySnapshot` per puzzle) and learns answer priors from it. It also warns in the log if fewer than 14 days are scheduled.
- **`actillion_generate --days 21`** creates puzzles only for days that have none, from today through 20 days ahead. Run daily, the calendar always shows 21 days ahead.
  - When the approved English/Science prompt pool runs short, it drafts new prompts with Claude, at most 12 a run. Drafts wait for approval in the admin.
  - Without `ANTHROPIC_API_KEY` it just schedules, using math templates for any slot that has no approved prompt.

`deploy/cron.sh` and `manage.py run_cron` add these guards:
- They **never migrate**. If `migrate --check --plan` fails (the web service hasn't finished deploying new code, or the database is unreachable), the run stops with `CRON ERROR`, exit code 1, and the check's own output: the names of the pending migrations, or the database error. The next day's run picks up.
- With `CUTOVER_HOLD=1` the script does nothing (see `docs/cutover-runbook.md`).
- Each job holds a Postgres advisory lock while it runs. A second copy started at the same time (a manual run, a Railway retry) prints `already running` and exits.
- `actillion_generate` still runs when `actillion_nightly` fails, because an unscheduled day is worse than a late snapshot. The run is then marked failed. Each day is scheduled in one transaction, so a failure never leaves half a day.

The tests are in `backend/config/tests_scheduled_jobs.py`:
- a digest run on a Sunday that's also the 1st sends 4 emails, and a second run sends 0;
- five nights of cron runs keep 21 days scheduled, and a rerun the same night changes nothing;
- an email that doesn't go out is retried by the next run, the failed run is marked failed and exits non-zero, and with email off nothing is claimed;
- a Sunday where every send fails is caught up on Monday (and not again on Tuesday), monthly reports on days 2 and 3 but not 4, and streak alerts at a 4-day gap but not 5;
- the advisory lock, and the script's guards.

## Setting it up (Railway dashboard, once, after the cutover)

**Set everything in the dashboard.** New Railway services can't use Config as Code, so `railway.json` doesn't apply to them: the cron services take only the settings below. This matches runbook step A4b, which moves the web service's settings into the dashboard too.

For each row of the table above:

1. Open the project and choose **+ New → GitHub Repo → `RahbeA/aptora-prep`**. Name the new service (`cron-actillion` or `cron-digests`).
2. **Settings → Source:** set the branch to the same one as the web service (`production` from Dec 28).
3. **Settings → Deploy:**
   - **Custom Start Command:** the start command from the table.
   - **Cron Schedule:** the schedule from the table.
   - **Healthcheck Path:** empty.
   - **Restart Policy:** Never. The job exits when it's done; a failed run waits for the next day, which is safe because every job can run twice. For digests the next day is inside the catch-up window, so it retries what failed.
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
  - No line starts with `CRON ERROR`, and digests has no `CommandError: N email(s) not sent`.
- **`/ops` → Control** shows the run under `send_digests` as the last scheduled run.
- **Run it again** (Run now, or the same command in a Railway shell on the web service, setup lines from runbook §1 first):
  - digests prints `Sent 0 email(s).`;
  - actillion prints `Scheduled 0 new day(s). 21 day(s) ready from today.`

From a Railway shell on the web service (paste the setup lines from runbook §1 first), you can always run a job by hand. These are the same commands, and they're safe at any time:

```sh
python manage.py run_cron digests                 # exactly what the cron service runs
python manage.py send_digests --dry-run            # what would go out today, sends nothing
python manage.py send_digests --triggered-by manual
python manage.py actillion_nightly
python manage.py actillion_generate --days 21
```

## Cost

Railway bills a cron service only while it runs: a few seconds to a minute a day each. That's the same
Railway plan, not a new paid service.
