# Local measurements · 13 December 2026

[Raw run records](benchmarks/20261213-134052.json) · [Targeting trials](benchmarks/vision/20261213-135135.json)

The Windows test used a single local API, SQLite and Playwright Chromium with a fresh browser for each task. Timing includes browser startup, control waits, verification, screenshots and a 550 ms inspection delay per recorded step. It excludes queue wait. The initial benchmark predates subsequent console and telemetry changes.

| Deterministic suite | Observed |
|---|---:|
| Eight scenarios × two sequential repetitions | 16 / 16 passed |
| Mean wall time | 2.098 s |
| Population standard deviation | 0.710 s |
| Range | 1.130–3.190 s |
| Recorded steps | 38 total, 2.375 per run |
| Failed tasks | 0 |
| Selector recoveries | 2 |
| Approval gates | 2 / 16 automatically accepted by harness |
| Live model requests and API spend | 0 |

A QA pass means the broken Print action was detected. Fallback uses a synthetic HTTP 503. Parallel checks two contexts in one task. Desktop was excluded. Run python bench.py with the API on loopback.

## Applying the catalog filter

The separate bench_vision.py makes three sequential passes over the same visible catalog and price cap. The hybrid trial deliberately hides the role. Only Apply targeting changes. Input and verification still use the DOM. These are component timings, not a pure vision agent comparison. The raw file records the exact local Ollama tag. No paid calls.

| Apply targeting | Success | Seconds per full run | Mean |
|---|---:|---|---:|
| Semantic role | 3/3 | 2.152, 2.414, 2.111 | 2.226 |
| Missing role → local VLM | 3/3 | 2.648, 2.918, 2.431 | 2.666 |
| Direct local VLM | 3/3 | 2.857, 2.877, 2.462 | 2.732 |

Each of six vision calls reported 636 tokens. Warm inference was 328–531 ms. An earlier separate call took 10.703 s. Small samples and fixed order limit inference. Desktop, end-to-end vision-only and multi-model quality comparisons remain unmeasured.
