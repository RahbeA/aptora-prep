# Postgres cutover runbook

Production still uses SQLite at **`/data/db.sqlite3`** on the Railway volume until you finish this
runbook. The app code now prefers `DATABASE_URL` (Postgres). Do not delete the SQLite volume until
the site has been stable on Postgres for several days.

## 1. Provision Postgres on Railway

Railway is the current host (`railway.json` + `Dockerfile`).

1. In the Aptora project: **New → Database → PostgreSQL**. Use Postgres 16 if the UI offers a version.
2. Open the new database → **Variables**. Copy the private `DATABASE_URL` (the one on the Railway
   internal network, not the public proxy URL).
3. Attach it to the **web service**: service → Variables → **Add variable reference**
   `DATABASE_URL` from the Postgres plugin.
4. **Backups:** enable volume/database backups and point-in-time restore on the Postgres service
   (Railway Postgres includes PITR on paid plans; confirm it is on before the window).
5. Leave `SQLITE_PATH=/data/db.sqlite3` in place until rollback is no longer needed. The running
   app ignores it once `DATABASE_URL` is set.

**Cost (ballpark, 2026):** Railway Postgres on Hobby is typically **~$5/month** for a small
instance; the existing web service stays on Hobby. A production-sized 1 GB RAM plugin is often
**$5–15/month**. Check Railway’s current Postgres pricing before the window. You do not need a
separate host (Neon/RDS) unless you later outgrow Railway.

Connection string shape:

```
postgres://USER:PASSWORD@HOST:5432/railway
```

Hosted hosts are not localhost, so Django sets `sslmode=require` automatically.

## 2. Maintenance window

Plan 15–30 minutes. Full-length traffic is still small; waitlist + accounts must not write during
the copy.

1. **Stop writes.** Railway → web service → set `MAINTENANCE_MODE=1` (optional
   `MAINTENANCE_UNTIL`, `MAINTENANCE_MESSAGE`) and **redeploy**. `/healthz` and `/admin` stay up;
   the public site and `/api` return 503.
2. **Copy SQLite, never migrate the live file.** From a Railway shell on the web service (volume
   still mounted at `/data`):

   ```sh
   cp /data/db.sqlite3 /data/db.sqlite3.cutover-copy
   ls -l /data/db.sqlite3 /data/db.sqlite3.cutover-copy
   ```

   Download `db.sqlite3.cutover-copy` to your laptop (Railway volume download, or
   `scp` / `railway shell` + local copy). Work only on that copy.

3. **Empty target database.** Create a throwaway DB first if you want a dry run
   (`aptora_cutover`). For go-live, use the Railway Postgres plugin database — it should contain
   **no application tables** besides what `migrate` will create. A brand-new plugin is empty.

4. **Preflight + load** (laptop, copy of the file, empty Postgres):

   ```sh
   cd /path/to/aptora
   docker compose up -d   # local dry run; maps Postgres to host port 55432
   export DATABASE_URL='postgres://aptora:aptora@127.0.0.1:55432/aptora_cutover'
   ./scripts/sqlite_to_postgres.sh /path/to/db.sqlite3.cutover-copy "$DATABASE_URL"
   ```

   The script: preflight → `dumpdata --natural-foreign --natural-primary` (excludes contenttypes,
   auth.permission, sessions, admin.logentry) → `migrate` → `loaddata` → sequence reset →
   per-table row counts.

   If preflight prints over-length strings, bad `choices`, NUL bytes, or broken FKs, **stop**. Fix
   in a local copy and re-run; do not load a dirty dump into prod Postgres.

5. **Compare counts.** The script fails if any model count differs. Re-run until it prints
   `Row counts match` and `Sequence check OK`.

## 3. Point the app at Postgres and smoke test

1. Confirm the **web** service `DATABASE_URL` is the Railway Postgres URL (plugin reference).
2. Deploy the Postgres-capable image (this branch). `deploy/start.sh` runs `migrate` then
   `load_content`. `load_content` skips rows with `console_edited=True`, so ops edits survive.
3. Remove `MAINTENANCE_MODE` (or set it to `0`) and redeploy.
4. Smoke test:
   - `GET /healthz` → 200
   - Log in as a known student
   - Waitlist signup (or `/admin/` waitlist row)
   - Start/submit a diagnostic
   - Django `/admin/`
   - `/ops` (owner account)

If `load_content` adds catalog rows that were missing, that is expected. It must not overwrite
`console_edited` questions.

## 4. Rollback

The original SQLite file on the volume is **never overwritten** by the script.

1. Put the site in maintenance again (`MAINTENANCE_MODE=1`).
2. On the web service, **unset `DATABASE_URL`** (disconnect the Postgres plugin variable).
3. Keep `SQLITE_PATH=/data/db.sqlite3`.
4. Redeploy a build that still allows SQLite when `DATABASE_URL` is unset. If this build is already
   in production, SQLite is **only** allowed when `DJANGO_DEBUG=1`, so rollback on this build
   requires either:
   - redeploying the **previous image** (Railway → Deployments → redeploy the last SQLite-era
     deploy), which still reads `SQLITE_PATH`, or
   - temporarily setting `DJANGO_DEBUG=1` (do not leave that on).
5. The recommended rollback is **redeploy the previous image** with `SQLITE_PATH=/data/db.sqlite3`
   and no `DATABASE_URL`.
6. Smoke test login. Writes during the Postgres window are **not** in SQLite; tell anyone who
   signed up in that interval to retry.

## 5. What to delete, and when

Wait **at least several stable days** (a week is safer):

1. Confirm backups/PITR on Postgres are succeeding.
2. Remove `SQLITE_PATH` from Railway variables.
3. Detach the `/data` volume from the web service after one more download of
   `db.sqlite3` kept offline.
4. Delete the Railway volume only after that offline copy exists.
5. You can drop the unused Postgres dry-run database if you created one.

Until then, leaving the volume attached (unread) is cheap insurance.
