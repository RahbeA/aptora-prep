#!/bin/sh
# Backup restore drill: dump a Postgres database, restore it into an EMPTY database, check every
# table's row count, and boot the app (DEBUG off) on the restored copy.
#
#   scripts/restore_drill.sh SOURCE_URL TARGET_URL [DUMPFILE]
#
#   SOURCE_URL  the database to back up (read-only: pg_dump only reads)
#   TARGET_URL  an empty database to restore into. Never production.
#   DUMPFILE    keep the dump here (default: a temp file, deleted at the end)
#
# Needs pg_dump/pg_restore at least as new as the source server, and the backend virtualenv
# (PYTHON=/path/to/python if `python` isn't it). Boots gunicorn on PORT (default 8011).
set -eu

SOURCE_URL=${1:?usage: $0 SOURCE_URL TARGET_URL [DUMPFILE]}
TARGET_URL=${2:?usage: $0 SOURCE_URL TARGET_URL [DUMPFILE]}
PY=${PYTHON:-python}
PORT=${PORT:-8011}
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)

if [ "$SOURCE_URL" = "$TARGET_URL" ]; then
  echo "Source and target are the same database." >&2
  exit 2
fi
if [ "$#" -ge 3 ]; then
  DUMP=$3
else
  DUMP=$(mktemp -t aptora-drill.XXXXXX)
  trap 'rm -f "$DUMP"' EXIT
fi

echo "==> 1. Target must be empty"
(cd "$ROOT/backend" && DJANGO_DEBUG=1 DATABASE_URL="$TARGET_URL" $PY manage.py pg_check_empty)

echo "==> 2. pg_dump (custom format)"
pg_dump --format=custom --no-owner --no-acl --file="$DUMP" "$SOURCE_URL"
echo "    $(wc -c < "$DUMP" | tr -d ' ') bytes"

echo "==> 3. pg_restore"
pg_restore --no-owner --no-acl --exit-on-error --dbname="$TARGET_URL" "$DUMP"

echo "==> 4. Row counts, table by table"
$PY - "$SOURCE_URL" "$TARGET_URL" <<'EOF'
import sys
import psycopg

def counts(url):
    with psycopg.connect(url) as conn:
        tables = [r[0] for r in conn.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname = current_schema() ORDER BY 1")]
        return {t: conn.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0] for t in tables}

src, dst = counts(sys.argv[1]), counts(sys.argv[2])
bad = [f"{t}: source={src.get(t)} restored={dst.get(t)}" for t in sorted(set(src) | set(dst)) if src.get(t) != dst.get(t)]
if bad:
    print("\n".join(bad))
    sys.exit("Row counts differ.")
print(f"    {len(src)} tables, {sum(src.values())} rows: identical")
EOF

echo "==> 5. Boot the app on the restored database (DEBUG off) on port $PORT"
cd "$ROOT/backend"
DJANGO_DEBUG=0 DJANGO_SECRET_KEY=restore-drill-only DATABASE_URL="$TARGET_URL" SECURE_SSL_REDIRECT=0 \
  DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost $PY manage.py migrate --check
DJANGO_DEBUG=0 DJANGO_SECRET_KEY=restore-drill-only DATABASE_URL="$TARGET_URL" SECURE_SSL_REDIRECT=0 \
  DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost $PY -m gunicorn config.wsgi --bind "127.0.0.1:$PORT" --workers 1 \
  --log-level warning &
GPID=$!
trap 'kill $GPID 2>/dev/null; rm -f "${DUMP:-}"' EXIT
[ "$#" -ge 3 ] && trap 'kill $GPID 2>/dev/null' EXIT
ok=0
for _ in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do
  if curl -sf "http://127.0.0.1:$PORT/healthz" >/dev/null; then ok=1; break; fi
  sleep 1
done
[ "$ok" = 1 ] || { echo "The app did not start." >&2; exit 1; }
for path in /healthz /api/status/ /api/actillion/today /; do
  code=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$PORT$path")
  echo "    GET $path -> $code"
  [ "$code" = 200 ] || { echo "Expected 200." >&2; exit 1; }
done
echo "Restore drill passed: the restored database has every row and the app boots on it."
