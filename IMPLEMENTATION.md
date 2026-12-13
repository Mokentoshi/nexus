# Implementation map

| Path | Responsibility |
|---|---|
| apps/core.py | Strict request types, Plan, SQLAlchemy entity and connection |
| apps/api.py | State transitions, SQL queue, SSE, idempotency, reports, static export |
| apps/router.py, cache.py | Structured generation adapters, budget gate, local plan cache and injected HTTP faults |
| apps/browser.py | Fixtures, control gates, replay, assertions, CSV, snapshots |
| apps/vision.py | Ollama point extraction, stale-frame and target check |
| apps/telemetry.py | Run spans in a bounded in-process exporter and histogram |
| apps/web/app | Console, product page, linear workflow editor, metrics |
| desktop | Linux-only fixed spreadsheet RPC |
| migrations | Initial runs migration |
| tests and scripts | Regression, smoke, screen recording and DB checks |
| benchmarks | Timestamped measurements |

The unit of persistence is a Run aggregate. Its state JSON holds task progress, usage, observations, command log, verification notes and artifacts. There is one operator and no shared identity system. UI workflow versions are browser-local.

API writes require X-Nexus set to 1. POST /api/runs accepts an optional Idempotency-Key. Send {"scenario":"catalog","ceiling":100}. Poll GET /api/runs/{id}, subscribe to /api/runs/{id}/events or POST /api/runs/{id}/pause and /resume. GET /api/runs?offset=50 returns the next 50 entries. Schemas are at /openapi.json.
