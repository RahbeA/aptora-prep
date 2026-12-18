#!/bin/sh
# Container entrypoint on Railway. Runs at start (not build) so migrate can
# reach the database (Postgres is only available while the service is running).
set -e
cd /app/backend

python manage.py migrate --noinput
# Shared cache table for throttles and cached config (no-op when it exists).
python manage.py createcachetable
python manage.py load_content
python manage.py load_act_forms
python manage.py load_act_diagnostic
python manage.py load_sat_diagnostic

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

exec gunicorn config.wsgi \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-3}" \
  --threads 4 \
  --access-logfile - \
  --forwarded-allow-ips "*"
