#!/bin/sh
# Entry point for Railway cron services (same image as the web service, different start command).
#
#   sh /app/deploy/cron.sh digests     # daily: send_digests (Sunday weekly, 1st monthly, streak alerts)
#   sh /app/deploy/cron.sh actillion   # daily after midnight ET: actillion_nightly, then actillion_generate --days 21
#
# Every job is safe to run twice: send_digests logs each email in DigestLog, actillion_nightly freezes a day
# only once, and actillion_generate only fills days that have no puzzle. The process exits when the job
# ends, which a Railway cron service needs. It never migrates: the web service does that.
# See docs/scheduled-jobs.md.
set -u

JOB=${1:-}
cd "${APP_BACKEND:-/app/backend}" || exit 1

if [ "${CUTOVER_HOLD:-0}" = 1 ]; then
  echo "CRON: CUTOVER_HOLD=1, the database is being moved. Skipping '$JOB'."
  exit 0
fi

# New code on an old schema would fail halfway through. Wait for the web deploy to migrate.
if ! python manage.py migrate --check >/dev/null 2>&1; then
  echo "CRON ERROR: the database has unapplied migrations (the web service migrates on deploy). Skipping '$JOB'." >&2
  exit 1
fi

run() {
  echo "CRON: manage.py $*"
  python manage.py "$@"
}

case "$JOB" in
  digests)
    run send_digests  # triggered_by "schedule": /ops → Control shows it as the last scheduled run
    ;;
  actillion)
    status=0
    run actillion_nightly || { echo "CRON ERROR: actillion_nightly failed" >&2; status=1; }
    # Fill the calendar even if freezing yesterday failed: an empty day is worse.
    run actillion_generate --days 21 || { echo "CRON ERROR: actillion_generate failed" >&2; status=1; }
    exit "$status"
    ;;
  *)
    echo "usage: $0 digests|actillion" >&2
    exit 2
    ;;
esac
