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
# This run's own PID file: a reused or shared WORK can't point stop() at another run's server, and this run
# never deletes another run's file.
PIDFILE="$WORK/server.$$.pid"
# A WORK that another run is still using would share its log, load, CSV and cookie files: refuse it.
for f in "$WORK"/server.*.pid; do
  [ -f "$f" ] || continue
  other=$(cat "$f" 2>/dev/null || true)
  if [ -n "$other" ] && kill -0 "$other" 2>/dev/null; then
    echo "Refusing: WORK $WORK is in use by a running rehearsal (PID $other). Use another WORK." >&2; exit 2
  fi
done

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
# Boot time = start.sh until /healthz answers. Railway's healthcheck timeout must be well above it.
serve() {
  # Something already answering on the port would pass every check below without our server ever starting.
  if curl -s -o /dev/null --max-time 2 "$BASE/healthz"; then
    echo "  FAIL something is already serving $BASE. Stop it or set PORT to a free port." >&2; exit 1
  fi
  b0=$(date +%s); sh "$ROOT/deploy/start.sh" >>"$LOG" 2>&1 & echo $! > "$PIDFILE"
  for _ in $(seq 1 900); do
    if curl -sf "$BASE/healthz" >/dev/null; then echo "  ok   booted in $(( $(date +%s) - b0 ))s (healthcheck timeout must be above this)"; return 0; fi
    sleep 1
  done; echo "  FAIL server did not start" >&2; exit 1; }
fail() { echo "  FAIL $*"; exit 1; }
# Run a command, indent its output, keep its exit code (a pipe into sed would hide it).
indented() { if out=$("$@" 2>&1); then rc=0; else rc=$?; fi; printf '%s\n' "$out" | sed 's/^/  /'; return "$rc"; }
# Stop only the server this run started (start.sh execs gunicorn, so the saved PID is its master).
# No PID file means this run never started one: leave whatever is on the port alone.
stop() { [ -f "$PIDFILE" ] || return 0
  pid=$(cat "$PIDFILE"); rm -f "$PIDFILE"
  kill "$pid" 2>/dev/null || return 0
  for _ in $(seq 1 30); do kill -0 "$pid" 2>/dev/null || return 0; sleep 1; done
  kill -9 "$pid" 2>/dev/null || true; }
trap stop EXIT
# dash runs the EXIT trap only on a normal exit, so turn signals into exits that clean up.
trap 'exit 143' TERM; trap 'exit 130' INT HUP
manage() { (cd "$ROOT/backend" && $PY manage.py "$@"); }

step "Runbook B2: deploy with CUTOVER_HOLD=1 (empty Postgres, no migrate)"
(CUTOVER_HOLD=1 MAINTENANCE_UNTIL="7:00 AM ET"; export CUTOVER_HOLD MAINTENANCE_UNTIL; serve)  # subshell: the hold flags must not leak
expect /healthz 200; expect / 503; expect /admin/login/ 503; expect /api/status/ 200

step "Runbook B3: load (sqlite_to_postgres.sh)"
sh "$ROOT/scripts/sqlite_to_postgres.sh" "$SRC" "$DEST" "$WORK/load" >>"$LOG" 2>&1 || { tail -30 "$LOG"; exit 1; }
grep -E "sha256|Installed|Rows match|Sequence check" "$LOG" | sed 's/^/  /'
grep -q "Rows match" "$LOG" && grep -q "Sequence check OK" "$LOG" || fail "load did not verify"

step "Runbook B4: waitlist CSV from the snapshot and from Postgres must be identical"
(cd "$ROOT/backend" && DJANGO_DEBUG=1 DATABASE_URL= SQLITE_PATH="$WORK/load/migrated-copy.sqlite3" \
  $PY manage.py export_waitlist_csv "$WORK/waitlist-sqlite.csv" >>"$LOG" 2>&1)
manage export_waitlist_csv "$WORK/waitlist-postgres.csv" >>"$LOG" 2>&1
cmp -s "$WORK/waitlist-sqlite.csv" "$WORK/waitlist-postgres.csv" || fail "waitlist CSVs differ"
echo "  ok   CSVs identical ($(wc -l < "$WORK/waitlist-postgres.csv" | tr -d ' ') lines)"

step "Runbook B5: console maintenance on, then restart without CUTOVER_HOLD (migrate + loaders)"
manage maintenance on --until "7:00 AM ET" --message "Moving to a new database." 2>>"$LOG"
stop
serve
grep -E "STARTUP WARNING" "$LOG" && echo "  (content step warnings above)" || echo "  ok   no STARTUP WARNING"
echo "  content steps that ran:"; grep -E "^==> [a-z_]+$" "$LOG" | sed 's/^/    /'
expect /healthz 200; expect / 503; expect /admin/login/ 200

step "Runbook B6: checks while still in maintenance"
indented manage pg_verify_cutover --sqlite "$WORK/load/migrated-copy.sqlite3" --app waitlist --app actillion --app auth \
  || fail "pg_verify_cutover after the loaders"

# Runbook B6, approved: close app sign-ups until launch (same one-liner as the runbook).
manage shell -c 'from django.core.cache import cache; from ops.models import SiteConfig as S; c = S.objects.get(pk=1); c.signups_open = False; c.save(); cache.delete("ops:config"); print("  ok   signups_open", c.signups_open)' 2>>"$LOG"

step "Runbook B7: maintenance off, public smoke test, new signup, Actillion play"
manage maintenance off 2>>"$LOG"
sleep 11  # the cached site config lives 10 s
indented sh "$ROOT/scripts/cutover_smoke.sh" "$BASE" --signup "rehearsal-new@example.invalid" --signups closed --xff-probe \
  || fail "smoke test"
manage shell -c "
from ops.models import AuditEvent as A
ip = A.objects.filter(action='admin.sign_in_failed', actor_label='xff-probe@example.invalid').latest('at').ip
print('  ok   proxy check recorded', ip, '(locally there is no edge proxy, so any address but a missing row is fine)')
" 2>>"$LOG"
manage shell -c "
from waitlist.models import WaitlistSignup as W
new = W.objects.get(email='rehearsal-new@example.invalid')
prev = W.objects.exclude(pk=new.pk).order_by('-id').first()
assert prev is None or new.id > prev.id, (new.id, prev.id)
print('  ok   new signup id', new.id, '> previous max', prev.id if prev else '(no earlier signups)')
" 2>>"$LOG"
JAR="$WORK/cookies"
play=$(curl -s -c "$JAR" -X POST "$BASE/api/actillion/plays" | $PY -c "import json,sys; print(json.load(sys.stdin)['playId'])")
# The player cookie is Secure (DEBUG off) and this is plain http, so send it by hand.
token=$(awk '$6 == "actillion_player" {print $7}' "$JAR")
curl -s -b "actillion_player=$token" -X POST "$BASE/api/actillion/plays/$play/rounds/1/open" >/dev/null
res=$(curl -s -b "actillion_player=$token" -X POST -H 'Content-Type: application/json' --data '{"raw": "zzz-not-an-answer"}' \
  "$BASE/api/actillion/plays/$play/rounds/1/answer")
case "$res" in *'"result"'*) echo "  ok   new Actillion play $play, round 1 answer -> $(echo "$res" | head -c 80)" ;;
  *) fail "Actillion answer: $res" ;; esac

# Section F, Jan 15: reopen sign-ups, and the smoke check sees it.
manage shell -c 'from django.core.cache import cache; from ops.models import SiteConfig as S; c = S.objects.get(pk=1); c.signups_open = True; c.save(); cache.delete("ops:config"); print("  ok   signups_open", c.signups_open)' 2>>"$LOG"
indented sh "$ROOT/scripts/cutover_smoke.sh" "$BASE" --signups open || fail "smoke test after reopening sign-ups"

step "Done. Log and files: $WORK"
