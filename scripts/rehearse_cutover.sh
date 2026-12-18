#!/bin/sh
# Local dress rehearsal of the whole production cutover, in the same order as docs/cutover-runbook.md,
# against a COPY of a SQLite database and an EMPTY local Postgres database. Never production.
#
#   scripts/rehearse_cutover.sh COPY.sqlite3 postgres://aptora:aptora@127.0.0.1:55432/aptora_rehearsal
#
# Needs: the backend virtualenv (PYTHON=...), curl, and a built frontend (FRONTEND_DIST=.../frontend/dist,
# default frontend/dist) plus `collectstatic` for /admin. Serves on PORT (default 8011).
# Prints how long each step took, so the runbook's duration table can be checked against real data.
set -eu

SRC=${1:?usage: $0 COPY.sqlite3 EMPTY_POSTGRES_URL}
DEST=${2:?usage: $0 COPY.sqlite3 EMPTY_POSTGRES_URL}
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
PY=${PYTHON:-python}
PORT=${PORT:-8011}
BASE="http://127.0.0.1:$PORT"
WORK=${WORK:-$(mktemp -d)}
LOG="$WORK/rehearsal.log"
mkdir -p "$WORK"

case "$DEST" in
  *railway*|*rlwy*|*amazonaws*|*neon.tech*) echo "Refusing a hosted database. Use a local, empty one." >&2; exit 2 ;;
esac

export DJANGO_DEBUG=0 DJANGO_SECRET_KEY=rehearsal-only SECURE_SSL_REDIRECT=0 \
  DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost DATABASE_URL="$DEST" APP_BACKEND="$ROOT/backend" \
  PORT WEB_CONCURRENCY=2 FRONTEND_DIST="${FRONTEND_DIST:-$ROOT/frontend/dist}" PYTHON="$PY"
PATH="$(dirname "$PY"):$PATH"

T0=$(date +%s)
step() { echo; echo "[$(( $(date +%s) - T0 ))s] $*"; }
code() { curl -s -o /dev/null -w '%{http_code}' "$BASE$1"; }
expect() { got=$(code "$1"); [ "$got" = "$2" ] && echo "  ok   $1 -> $got" || { echo "  FAIL $1 -> $got (want $2)"; exit 1; }; }
serve() { sh "$ROOT/deploy/start.sh" >>"$LOG" 2>&1 & echo $! > "$WORK/server.pid"
  for _ in $(seq 1 900); do curl -sf "$BASE/healthz" >/dev/null && return 0; sleep 1; done; echo "server did not start" >&2; exit 1; }
stop() { pkill -f "gunicorn config.wsgi --bind 0.0.0.0:$PORT" 2>/dev/null || true; sleep 2; }
trap stop EXIT
manage() { (cd "$ROOT/backend" && $PY manage.py "$@"); }

step "Runbook B2: deploy with CUTOVER_HOLD=1 (empty Postgres, no migrate)"
(CUTOVER_HOLD=1 MAINTENANCE_UNTIL="7:00 AM ET"; export CUTOVER_HOLD MAINTENANCE_UNTIL; serve)  # subshell: the hold flags must not leak
expect /healthz 200; expect / 503; expect /admin/login/ 503; expect /api/status/ 200

step "Runbook B3: load (sqlite_to_postgres.sh)"
sh "$ROOT/scripts/sqlite_to_postgres.sh" "$SRC" "$DEST" "$WORK/load" >>"$LOG" 2>&1 || { tail -30 "$LOG"; exit 1; }
grep -E "sha256|Installed|Rows match|Sequence check" "$LOG" | sed 's/^/  /'

step "Runbook B4: waitlist CSV from the snapshot and from Postgres must be identical"
(cd "$ROOT/backend" && DJANGO_DEBUG=1 DATABASE_URL= SQLITE_PATH="$WORK/load/migrated-copy.sqlite3" \
  $PY manage.py export_waitlist_csv "$WORK/waitlist-sqlite.csv" >>"$LOG" 2>&1)
manage export_waitlist_csv "$WORK/waitlist-postgres.csv" >>"$LOG" 2>&1
cmp "$WORK/waitlist-sqlite.csv" "$WORK/waitlist-postgres.csv" && echo "  ok   CSVs identical ($(wc -l < "$WORK/waitlist-postgres.csv" | tr -d ' ') lines)"

step "Runbook B5: console maintenance on, then restart without CUTOVER_HOLD (migrate + loaders)"
manage maintenance on --until "7:00 AM ET" --message "Moving to a new database." 2>>"$LOG"
stop
serve
grep -E "STARTUP WARNING" "$LOG" && echo "  (content step warnings above)" || echo "  ok   no STARTUP WARNING"
expect /healthz 200; expect / 503; expect /admin/login/ 200

step "Runbook B6: checks while still in maintenance"
manage pg_verify_cutover --sqlite "$WORK/load/migrated-copy.sqlite3" --app waitlist --app actillion --app auth 2>&1 | sed 's/^/  /'

# Runbook B6, approved: close app sign-ups until launch (same one-liner as the runbook).
manage shell -c 'from django.core.cache import cache; from ops.models import SiteConfig as S; c = S.objects.get(pk=1); c.signups_open = False; c.save(); cache.delete("ops:config"); print("  ok   signups_open", c.signups_open)' 2>>"$LOG"

step "Runbook B7: maintenance off, public smoke test, new signup, Actillion play"
manage maintenance off 2>>"$LOG"
sleep 11  # the cached site config lives 10 s
sh "$ROOT/scripts/cutover_smoke.sh" "$BASE" --signup "rehearsal-new@example.invalid" --signups closed --xff-probe | sed 's/^/  /'
manage shell -c "
from ops.models import AuditEvent as A
ip = A.objects.filter(action='admin.sign_in_failed', actor_label='xff-probe@example.invalid').latest('at').ip
print('  ok   proxy check recorded', ip, '(locally there is no edge proxy, so any address but a missing row is fine)')
" 2>>"$LOG"
manage shell -c "
from waitlist.models import WaitlistSignup as W
new = W.objects.get(email='rehearsal-new@example.invalid')
print('  ok   new signup id', new.id, '> previous max', W.objects.exclude(pk=new.pk).order_by('-id').first().id)
" 2>>"$LOG"
JAR="$WORK/cookies"
play=$(curl -s -c "$JAR" -X POST "$BASE/api/actillion/plays" | $PY -c "import json,sys; print(json.load(sys.stdin)['playId'])")
# The player cookie is Secure (DEBUG off) and this is plain http, so send it by hand.
token=$(awk '$6 == "actillion_player" {print $7}' "$JAR")
curl -s -b "actillion_player=$token" -X POST "$BASE/api/actillion/plays/$play/rounds/1/open" >/dev/null
res=$(curl -s -b "actillion_player=$token" -X POST -H 'Content-Type: application/json' --data '{"raw": "zzz-not-an-answer"}' \
  "$BASE/api/actillion/plays/$play/rounds/1/answer")
echo "  ok   new Actillion play $play, round 1 answer -> $(echo "$res" | head -c 80)"

# Section F, Jan 15: reopen sign-ups, and the smoke check sees it.
manage shell -c 'from django.core.cache import cache; from ops.models import SiteConfig as S; c = S.objects.get(pk=1); c.signups_open = True; c.save(); cache.delete("ops:config"); print("  ok   signups_open", c.signups_open)' 2>>"$LOG"
sh "$ROOT/scripts/cutover_smoke.sh" "$BASE" --signups open | grep -E "sign-ups|passed|FAIL" | sed 's/^/  /'

step "Done. Log and files: $WORK"
