#!/bin/sh
# Container entrypoint on Railway. Runs at start (not build) because the
# SQLite volume is only mounted while the service is running.
set -e
cd /app/backend

if [ -n "$SQLITE_PATH" ]; then
  mkdir -p "$(dirname "$SQLITE_PATH")"
fi

python manage.py migrate --noinput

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

# SQLite allows one writer at a time, so keep workers low and use threads.
exec gunicorn config.wsgi \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-2}" \
  --threads 4 \
  --access-logfile - \
  --forwarded-allow-ips "*"
