#!/bin/sh
# Container entrypoint on Railway. Runs at start (not build) so migrate can
# reach the database (Postgres is only available while the service is running).
#
# Order: migrate and the cache table must succeed (the site can't run without them).
# Content loaders and importers come after and never stop the site from starting:
# a failure is logged as "STARTUP WARNING" and the site starts with the content it had.
#
# CUTOVER_HOLD=1 (database cutover only, docs/cutover-runbook.md): skip everything that
# touches the database and start the web server in hold mode (config/maintenance.py).
set -e
cd "${APP_BACKEND:-/app/backend}"

# Run a content step; log a failure and carry on.
optional() {
  echo "==> $*"
  if ! python manage.py "$@"; then
    echo "STARTUP WARNING: 'manage.py $*' failed. The site is starting with the content it already had." >&2
  fi
}

if [ "$CUTOVER_HOLD" = "1" ]; then
  echo "CUTOVER_HOLD=1: no migrate, no loaders. The site answers 503 until the cutover is finished."
else
  python manage.py migrate --noinput
  # Shared cache table for throttles and cached config (no-op when it exists).
  python manage.py createcachetable

  optional load_content
  optional load_act_forms
  optional load_act_diagnostic
  optional load_sat_diagnostic

  # Course-map importers (Lane 2, K0). Idempotent upserts from /app/content. Skipped until the
  # commands exist in this build, and entirely with SKIP_CONTENT_IMPORT=1.
  if [ "$SKIP_CONTENT_IMPORT" = "1" ]; then
    echo "SKIP_CONTENT_IMPORT=1: course-map importers skipped."
  else
    commands=$(python manage.py help --commands 2>/dev/null || true)
    has() { printf '%s\n' "$commands" | grep -qx "$1"; }
    if has import_course_map; then
      optional import_course_map
      if has import_video_manifest && [ -f ../content/videos/manifest.csv ]; then
        optional import_video_manifest
      fi
    fi
    # Last, after the loaders above and the course map if there is one; it doesn't need K0's importer (Lane 6).
    if has apply_skill_crosswalk; then optional apply_skill_crosswalk; fi
  fi

  # Optional: create the admin user on first boot. Set DJANGO_SUPERUSER_USERNAME,
  # DJANGO_SUPERUSER_EMAIL and DJANGO_SUPERUSER_PASSWORD, deploy once, then remove
  # DJANGO_SUPERUSER_PASSWORD from the variables.
  if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
    if out=$(python manage.py createsuperuser --noinput 2>&1); then
      echo "Created admin user $DJANGO_SUPERUSER_USERNAME"
    elif echo "$out" | grep -q "already taken"; then
      echo "Admin user $DJANGO_SUPERUSER_USERNAME already exists"
    else
      echo "Could not create admin user: $out"
    fi
  fi
fi

exec gunicorn config.wsgi \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-3}" \
  --threads 4 \
  --access-logfile - \
  --forwarded-allow-ips "*"
