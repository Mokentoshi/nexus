FROM node:24-bookworm-slim AS web
WORKDIR /web
COPY apps/web/package*.json ./
RUN npm ci
COPY apps/web .
RUN node node_modules/next/dist/bin/next build --webpack
FROM python:3.12-slim-bookworm
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/browsers PYTHONDONTWRITEBYTECODE=1
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && python -m playwright install --with-deps chromium --only-shell && useradd -m nexus
COPY apps/*.py apps/
COPY fixtures fixtures/
COPY benchmarks benchmarks/
COPY alembic.ini .
COPY migrations migrations/
COPY --from=web /web/out apps/web/out
USER nexus
CMD ["sh","-c","alembic upgrade head && exec uvicorn apps.api:app --host 0.0.0.0 --port 8765"]

