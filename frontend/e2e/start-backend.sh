#!/usr/bin/env bash
# Starts Django for the e2e run on a fresh SQLite file, with the sample puzzle scheduled for today.
set -euo pipefail
cd "$(dirname "$0")/../../backend"
PY="${PYTHON:-python}"
export DJANGO_DEBUG=1
export SQLITE_PATH="${E2E_SQLITE_PATH:-/tmp/actillion-e2e.sqlite3}"
rm -f "$SQLITE_PATH" "$SQLITE_PATH-wal" "$SQLITE_PATH-shm"
"$PY" manage.py migrate -v0
"$PY" manage.py actillion_seed --days 2
exec "$PY" manage.py runserver 127.0.0.1:8000 --noreload
