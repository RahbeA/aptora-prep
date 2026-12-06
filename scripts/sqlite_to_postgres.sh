#!/bin/sh
# Copy a SQLite file into an empty Postgres database.
# Never pass the live production file — copy it first.
#
# Usage:
#   scripts/sqlite_to_postgres.sh /path/to/copy.sqlite3 postgres://user:pass@127.0.0.1:5432/aptora_cutover
#
set -eu

if [ "$#" -lt 2 ]; then
  echo "Usage: $0 /path/to/sqlite-copy.sqlite3 postgres://USER:PASS@HOST:5432/DBNAME" >&2
  exit 2
fi

SRC=$(python3 -c "import os,sys; print(os.path.abspath(sys.argv[1]))" "$1")
DEST_URL=$2
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
BACKEND="$ROOT/backend"

if [ ! -f "$SRC" ]; then
  echo "SQLite copy not found: $SRC" >&2
  exit 1
fi

case "$SRC" in
  /data/db.sqlite3|/srv/aptora/data/db.sqlite3)
    echo "Refusing to read a live production path. Copy the file first." >&2
    exit 1
    ;;
esac

MANAGE="python manage.py"
cd "$BACKEND"

WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
DUMP="$WORK/dump.json"

echo "==> Preflight against SQLite copy"
DJANGO_DEBUG=1 SQLITE_PATH="$SRC" DATABASE_URL= $MANAGE pg_preflight

echo "==> dumpdata"
DJANGO_DEBUG=1 SQLITE_PATH="$SRC" DATABASE_URL= $MANAGE dumpdata \
  --natural-foreign --natural-primary \
  -e contenttypes -e auth.permission -e sessions -e admin.logentry \
  --indent 2 -o "$DUMP"
echo "    wrote $DUMP ($(wc -c < "$DUMP") bytes)"

echo "==> migrate empty Postgres"
DJANGO_DEBUG=1 DATABASE_URL="$DEST_URL" $MANAGE migrate --noinput

echo "==> loaddata"
DJANGO_DEBUG=1 DATABASE_URL="$DEST_URL" $MANAGE loaddata "$DUMP"

echo "==> reset sequences"
DJANGO_DEBUG=1 DATABASE_URL="$DEST_URL" $MANAGE pg_reset_sequences

echo "==> verify counts and next insert"
DJANGO_DEBUG=1 DATABASE_URL="$DEST_URL" $MANAGE pg_verify_cutover --sqlite "$SRC"

echo "Cutover load succeeded. Point the app at DATABASE_URL when you are ready (see docs/postgres-cutover.md)."
