# Verification record • 13 December 2026

On Windows 11 Pro a fresh Python virtual environment installed requirements.txt. pip check reported no broken requirements. The final npm ci installed 177 packages. Next 16.5.1 production export generated / and /about. Strict TypeScript, ESLint, mypy on apps excluding web, Ruff lint and formatting passed. mypy does not prove correctness inside every untyped function.

The final clean-environment run of python -m pytest -q completed with **27 passed in 39.65 s**. It used the running local API with Ollama enabled. Tests include schema rejection, overspend, malformed model output, HTTP fallback, two cloud protocol fixtures, workflow bypass attempts, interrupted replay, write-intent refusal, Chromium, Firefox, WebKit, API controls, local planning, real vision and UI. Chromium exercised 1440 × 900 and 390 × 844. This is not a full accessibility audit.

Additional checks

- Booted a fresh SQLite database with Alembic revision 001.
- Started temporary PostgreSQL 16.2 on loopback with SCRAM, applied Alembic, executed a catalog run through TestClient, checked success via SQL and stopped the server. Reproduce in a Windows project venv with pgserver==0.1.4 and scripts/Test-Postgres.ps1. The TestClient emitted an httpx deprecation warning. The container targets PostgreSQL 17.
- Terminated our API during CRM approval, restarted on the same DB, observed a second approval request, approved once and verified open/find/fill/save in the successful event sequence.
- npm audit and pip-audit -r requirements.txt reported no known vulnerabilities on this run. They do not cover the container OS or all optional tools.
- See [benchmarks](BENCHMARK_REPORT.md) for separate timing trials. scripts/capture.py requires imageio-ffmpeg==0.8.2 and records the local console.
- Docker image builds, desktop interactions, live Redis, live remote providers, Grafana and GitHub Actions remain unverified. Run the Container lab workflow on a Linux host to exercise Compose and desktop.

- Independent probes verified Selenium and Puppeteer on the offline catalog, CDP browser version inspection, and local Browser Use startup, reattachment and shutdown. Docker Compose v5.8.1 validated the configuration with the monitoring profile.
