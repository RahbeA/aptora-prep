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

## Deploy

1. You need a server with a persistent disk. SQLite loses data on hosts with temporary filesystems.
2. Front end: `npm ci && npm run build`, which produces `frontend/dist`.
3. Back end: set the variables in `backend/.env.example`, then
   ```bash
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py collectstatic --noinput
   gunicorn config.wsgi --bind 127.0.0.1:8000
   ```
   Run gunicorn under systemd or similar so it restarts.
4. Serve with `deploy/Caddyfile`.
5. Submit one real signup on the live site and confirm it appears in the admin.
6. Back up the database daily: `sqlite3 $SQLITE_PATH ".backup /backups/aptora-$(date +%F).sqlite3"`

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
