#!/bin/sh
# Copy a SQLite database into an EMPTY Postgres database, then prove the copy is exact.
#
#   scripts/sqlite_to_postgres.sh SOURCE.sqlite3 postgres://USER:PASS@HOST:5432/DB [WORKDIR]
#
# SOURCE is only ever read (a snapshot is taken with SQLite's backup API), so it is safe to point
# at /data/db.sqlite3 once nothing is writing to it (CUTOVER_HOLD=1, see docs/cutover-runbook.md).
# WORKDIR keeps the snapshot, the migrated copy and the JSON dump; default: a temp folder, deleted.
#
# Steps:
#   1. snapshot SOURCE                       5. refuse a target that already has tables
#   2. migrate the snapshot to this code     6. migrate + loaddata into Postgres
#      (production runs older code)          7. reset id sequences
#   3. pg_preflight (Postgres-only rules)    8. pg_verify_cutover: every row, every sequence
#   4. dumpdata
set -eu

if [ "$#" -lt 2 ]; then
  echo "Usage: $0 SOURCE.sqlite3 postgres://USER:PASS@HOST:5432/DBNAME [WORKDIR]" >&2
  exit 2
fi

PY=${PYTHON:-python}
SRC=$($PY -c "import os,sys; print(os.path.abspath(sys.argv[1]))" "$1")
DEST_URL=$2
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)

case "$DEST_URL" in
  postgres://*|postgresql://*) ;;
  *) echo "The target must be a postgres:// URL." >&2; exit 2 ;;
esac
if [ ! -f "$SRC" ]; then
  echo "SQLite file not found: $SRC" >&2
  exit 1
fi

if [ "$#" -ge 3 ]; then
  WORK=$3
  mkdir -p "$WORK"
  WORK=$(cd "$WORK" && pwd)
else
  WORK=$(mktemp -d)
  trap 'rm -rf "$WORK"' EXIT
fi
SNAP="$WORK/source-snapshot.sqlite3"
FWD="$WORK/migrated-copy.sqlite3"
DUMP="$WORK/dump.json_exact"  # microsecond datetimes (ops/management/exact_json.py)
rm -f "$SNAP" "$FWD" "$DUMP"

cd "$ROOT/backend"
# Every step runs with DEBUG=1 so the SQLite side is allowed; nothing here serves web requests.
on_sqlite() { DJANGO_DEBUG=1 DATABASE_URL= SQLITE_PATH="$FWD" CUTOVER_HOLD=0 $PY manage.py "$@"; }
on_pg() { DJANGO_DEBUG=1 DATABASE_URL="$DEST_URL" CUTOVER_HOLD=0 $PY manage.py "$@"; }

echo "==> 1. Snapshot $SRC (read-only)"
$PY - "$SRC" "$SNAP" <<'EOF'
import hashlib, sqlite3, sys
src = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
dst = sqlite3.connect(sys.argv[2])
src.backup(dst)
ok = dst.execute("PRAGMA integrity_check").fetchone()[0]
dst.close(); src.close()
if ok != "ok":
    sys.exit(f"integrity_check failed on the snapshot: {ok}")
digest = hashlib.sha256(open(sys.argv[2], "rb").read()).hexdigest()
print(f"    snapshot OK, sha256 {digest}")
EOF
cp "$SNAP" "$FWD"

echo "==> 2. Migrate a copy of the snapshot to this code's schema"
on_sqlite migrate --noinput -v1

echo "==> 3. Preflight"
on_sqlite pg_preflight --sqlite "$FWD"

echo "==> 4. dumpdata"
on_sqlite dumpdata --format json_exact --natural-foreign \
  -e contenttypes -e auth.permission -e sessions -e admin.logentry \
  -o "$DUMP"
echo "    wrote $DUMP ($(wc -c < "$DUMP" | tr -d ' ') bytes)"

echo "==> 5. Target must be empty"
on_pg pg_check_empty

echo "==> 6. Migrate Postgres and load"
on_pg migrate --noinput -v1
DJANGO_CACHE=db on_pg createcachetable  # the shared cache table (DEBUG=1 alone would use memory)
on_pg loaddata "$DUMP"

echo "==> 7. Reset id sequences"
on_pg pg_reset_sequences

echo "==> 8. Verify"
on_pg pg_verify_cutover --sqlite "$FWD"

echo "Cutover load succeeded. Kept in: $WORK"
