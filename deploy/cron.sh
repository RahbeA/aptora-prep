#!/bin/sh
# Entry point for Railway cron services (same image as the web service, different start command).
#
#   sh /app/deploy/cron.sh digests     # daily: send_digests (Sunday weekly, 1st monthly, streak alerts)
#   sh /app/deploy/cron.sh actillion   # daily after midnight ET: actillion_nightly, then actillion_generate --days 21
#
# The job itself runs in `manage.py run_cron`, under a per-job Postgres advisory lock. Every job is safe to
# run twice. The process exits when the job ends, which a Railway cron service needs. It never migrates:
# the web service does that. See docs/scheduled-jobs.md.
set -u

JOB=${1:-}
case "$JOB" in
  digests|actillion) ;;
  *) echo "usage: $0 digests|actillion" >&2; exit 2 ;;
esac
cd "${APP_BACKEND:-/app/backend}" || exit 1

if [ "${CUTOVER_HOLD:-0}" = 1 ]; then
  echo "CRON: CUTOVER_HOLD=1, the database is being moved. Skipping '$JOB'."
  exit 0
fi

# New code on an old schema would fail halfway through. Wait for the web deploy to migrate.
# `migrate --check` exits 1 both for unapplied migrations and for errors (e.g. the database is down), so
# its own output is printed to tell them apart; --plan makes it name the pending migrations.
if ! out=$(python manage.py migrate --check --plan 2>&1); then
  echo "CRON ERROR: 'manage.py migrate --check --plan' failed, so '$JOB' was skipped. Its output:" >&2
  printf '%s\n' "$out" | grep -v '^ ' | tail -20 >&2  # unindented lines: migration names, or the error itself
  exit 1
fi

exec python manage.py run_cron "$JOB"
