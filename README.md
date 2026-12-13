# ![NEXUS · Browser automation lab](cover.svg)

**Inspect a browser task from plan to evidence.** NEXUS runs Playwright against local fixtures. Step through a proposed change, approve or reject it, then inspect the trace and exported result. The default planner works without a model key.

[Start](#start) · [Demo guide](DEMO_GUIDE.md) · [Architecture](ARCHITECTURE.md) · [Benchmarks](BENCHMARK_REPORT.md) · [Limitations](KNOWN_LIMITATIONS.md)

![Catalog run in Chromium](docs/demo.gif)

[Desktop](docs/console.png) · [Mobile](docs/mobile.png) · [Result](docs/result.png)

The optional model can select a task template or inspect a local screenshot. This build is under development. Review the [limitations](KNOWN_LIMITATIONS.md) before deployment.

## Three runs to inspect

| Scenario | What to try | Evidence |
| --- | --- | --- |
| Catalog research | Set a budget of 100 and check the matching item against the source page. | [Result](docs/result.png) and the CSV export |
| CRM update | Reject the proposed write in Step mode, then repeat with approval. | [Walkthrough](DEMO_GUIDE.md) and [approval boundaries](SECURITY_REVIEW.md) |
| DOM recovery | Follow a run after the fixture changes its target ID. | [Test report](TEST_REPORT.md) and [benchmarks](BENCHMARK_REPORT.md) |

Use the bundled fixtures for these runs. Demo mode requires no model key.

## Start

From the repository root with Docker Engine and Compose v2

```sh
docker compose up --build
```

Open [Playground](http://127.0.0.1:8765/), [product](http://127.0.0.1:8765/about/) or [OpenAPI](http://127.0.0.1:8765/docs). The Compose path is supplied for Linux and Windows with Docker Desktop, still awaiting a full container run. For local monitoring use `docker compose --profile monitor up --build` and [Grafana](http://127.0.0.1:3000/) Explore with `nexus_runs_total`. The desktop viewer is intended for [noVNC](http://127.0.0.1:6080/vnc.html). Never expose these ports publicly. Stop with `docker compose down`. The named database volume survives.

### Native Windows 11

This was the tested browser path. Use Python 3.11 or 3.12, Node.js 24 and npm. Run the commands below from the repository root. Stop any previous instance before restarting. The launcher prepares a virtual environment and installs missing dependencies on first use. It builds the web app if needed and starts the local API.

```powershell
.\Start-Nexus.ps1
```

For manual setup on a fresh checkout

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m playwright install chromium firefox webkit
Set-Location apps/web
npm.cmd ci
npm.cmd run build
Set-Location ../..
.venv\Scripts\python -m alembic upgrade head
.venv\Scripts\python -m uvicorn apps.api:app --port 8765
```

### Native Linux

Install Python with venv, Node and npm, GNU Make and Playwright's browser system libraries. In a clean checkout run

```sh
python3 -m venv .venv
. .venv/bin/activate
make setup
make serve
```

Run one API process. Native mode uses SQLite and does not automate your desktop. For PostgreSQL supply DATABASE_URL using postgresql+psycopg, then run Alembic before starting. Use a fresh database. Opening an unmigrated database via the API creates tables without Alembic metadata.

## Local and optional cloud inference

Demo requires no key. For Local AI, set OLLAMA_MODEL to an exact installed tag from `ollama list` before launch. OLLAMA_URL defaults to http://127.0.0.1:11434 on native hosts. Check the [structured-output contract](https://docs.ollama.com/capabilities/structured-outputs). The goal goes to the configured endpoint. Do not enter private data.

The MODELS environment variable accepts a server-side JSON array. For example, for a local OpenAI-compatible vLLM service

```json
[{"local":true,"url":"http://127.0.0.1:8000/v1","model":"installed-name","kind":"compatible","rate":0}]
```

Set OLLAMA_MODEL for the console's local selector. Compatible-only local configurations can use the API. For remote models use local=false, an HTTPS base ending in /v1, a positive conservative USD rate per million tokens, and key naming an environment variable. Use kind anthropic for /messages, or compatible for /chat/completions including [Gemini's compatible endpoint](https://ai.google.dev/gemini-api/docs/openai). Cloud requires explicit selection and budget. Pricing is an estimate. Use provider spend controls. No cloud accounts were used.

## Verify

With the API running on 8765 and all Playwright engines installed, in another activated shell

```sh
python -m pytest -q
python bench.py
python bench_vision.py
```

The last command needs a local model with vision. The CRM benchmark automatically approves writes to its disposable fixture. Never point it at another environment. Additional commands and measured results are in [TEST_REPORT](TEST_REPORT.md) and [BENCHMARK_REPORT](BENCHMARK_REPORT.md).

## Engineering

Python, FastAPI, Pydantic, asyncio, SQLAlchemy, Alembic, Playwright, Redis, OpenTelemetry, Prometheus. Next.js static export, React, strict TypeScript, React Flow, Recharts, Lucide, Geist, custom CSS.

[Architecture](ARCHITECTURE.md) · [Decisions](DECISIONS.md) · [Implementation](IMPLEMENTATION.md) · [Security](SECURITY_REVIEW.md) · [Interview](INTERVIEW_GUIDE.md) · [Portfolio](PORTFOLIO_CASE.md) · [Roadmap](NEXT_STEPS.md)
