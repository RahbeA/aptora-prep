# One image for the whole site: React landing page + Django API/admin.

# --- 1. Build the front end -------------------------------------------------
FROM node:22-slim AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
# Empty = call /api on the same domain (what we want on Railway).
ARG VITE_API_BASE_URL=""
ENV VITE_API_BASE_URL=${VITE_API_BASE_URL}
# Desmos browser key (decision 9): Railway passes the service variable in at build time. Never hard-code it.
ARG VITE_DESMOS_API_KEY=""
ENV VITE_DESMOS_API_KEY=${VITE_DESMOS_API_KEY}
RUN npm run build

# --- 2. Run Django ----------------------------------------------------------
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1
WORKDIR /app

COPY backend/requirements.txt backend/requirements.txt
RUN pip install -r backend/requirements.txt

COPY backend/ backend/
# Course-map CSVs read by the content importers in deploy/start.sh (backend/../content).
COPY content/ content/
# Cutover tools (scripts/sqlite_to_postgres.sh), run from a Railway shell during the cutover.
COPY scripts/ scripts/
COPY --from=frontend /app/frontend/dist frontend/dist
COPY deploy/start.sh deploy/start.sh
# Railway cron services run this instead of start.sh (docs/scheduled-jobs.md).
COPY deploy/cron.sh deploy/cron.sh
RUN chmod +x deploy/start.sh deploy/cron.sh

# collectstatic needs a key to import settings; this one is only used at build time.
RUN cd backend && DJANGO_SECRET_KEY=build-only DJANGO_DEBUG=1 python manage.py collectstatic --noinput \
    && python -m whitenoise.compress /app/frontend/dist

WORKDIR /app/backend
CMD ["/app/deploy/start.sh"]
