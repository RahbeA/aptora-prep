# Aptora waitlist site (aptoraprep.com)

React + TypeScript + Tailwind front end, Django REST Framework back end, SQLite storage.

## Run it locally (two terminals)

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DJANGO_DEBUG=1
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

```bash
cd frontend
npm install
npm run dev          # http://localhost:5173, /api is proxied to Django
```

Signups: http://localhost:8000/admin/ (select rows, then "Export selected signups as CSV").
Tests: `DJANGO_DEBUG=1 python manage.py test waitlist`

## Deploy on Railway

The repo deploys as **one Railway service**: the `Dockerfile` builds the React site, and Django
serves it (via WhiteNoise) alongside `/api` and `/admin` on the same domain. No CORS, no Caddy.
`railway.json` tells Railway to use the Dockerfile and to healthcheck `/healthz`.

1. Push this repo to GitHub, then in Railway: **New Project → Deploy from GitHub repo**.
2. **Add a volume** to the service (right-click the service → Attach volume), mount path `/data`.
   Without it, every redeploy wipes the SQLite database and all signups.
3. **Variables** (service → Variables):

   | Variable | Value |
   | --- | --- |
   | `DJANGO_SECRET_KEY` | a long random string (`python -c "import secrets; print(secrets.token_urlsafe(50))"`) |
   | `SQLITE_PATH` | `/data/db.sqlite3` |
   | `NUM_PROXIES` | `1` |
   | `DJANGO_SUPERUSER_USERNAME` | your admin username (first deploy only) |
   | `DJANGO_SUPERUSER_EMAIL` | your email (first deploy only) |
   | `DJANGO_SUPERUSER_PASSWORD` | a strong password (delete this variable after the first deploy) |

4. **Settings → Networking → Generate Domain.** The `*.up.railway.app` domain is trusted
   automatically (`RAILWAY_PUBLIC_DOMAIN`). Redeploy once after generating it.
5. **Custom domain:** add `aptoraprep.com` (and `www`) under Networking, create the DNS records
   Railway shows, then set
   `DJANGO_ALLOWED_HOSTS=aptoraprep.com,www.aptoraprep.com` and
   `DJANGO_CSRF_TRUSTED_ORIGINS=https://aptoraprep.com,https://www.aptoraprep.com`.
6. Submit one real signup on the live site and confirm it appears at `/admin/`.
7. Back up: enable volume backups in Railway, or periodically download signups as CSV from the admin.

Migrations run on every boot (`deploy/start.sh`). Keep the service at **one replica**; SQLite on a
volume can't be shared between replicas.

### Other hosts

`deploy/Caddyfile` is still here for a plain VPS: build `frontend/dist`, run
`deploy/start.sh` (or `gunicorn config.wsgi`), and point Caddy at it.

## API

`POST /api/waitlist/` with JSON `first_name`, `email`, optional `role` (student, parent, educator),
`signup_location`, `utm_source`, `utm_medium`, `utm_campaign`, `referrer`, `referred_by_code`.

Returns `200 {"ok": true}` (also for repeat emails, so nobody can probe who signed up),
`400` with `errors`, or `429` when rate limited (60/hour per IP, `WAITLIST_THROTTLE` to change).
Rate limits are counted per gunicorn worker; use a shared cache if you need them exact.

To use your existing Django project instead, copy the `waitlist` app into it, add it,
`rest_framework` and the throttle rate to settings, include `waitlist.urls` under `api/`, and migrate.

## Where to change things

| What | File |
| --- | --- |
| Contact email, social links | `frontend/src/config/site.ts` |
| API base URL | `VITE_API_BASE_URL` (see `frontend/.env.example`) |
| API calls | `frontend/src/lib/waitlist.ts` |
| Analytics provider | `frontend/src/lib/analytics.ts` |
| Ace and his animations | `frontend/src/components/Ace.tsx`, `src/index.css` |
| Confirmation email / email tool sync | marked hook in `backend/waitlist/views.py` |
| Referral program | `?ref=` is already stored; add a referral code field to the model |

## Before launch

- Have the Privacy Policy and Terms reviewed (`frontend/public/`). Your audience includes minors.
- Add a real contact email, in the site config and in the Privacy Policy.
- No confirmation email is sent yet.
- The logo is a hand-traced SVG of your PNG; swap in an original vector if you have one.
