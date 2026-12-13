# Architecture decision records

| ADR | Decision and reason | Alternative | Cost and consequence |
|---|---|---|---|
| 01 | Playwright contexts offer role locators, accessibility snapshots and route interception in one API. | Selenium WebDriver | Browser binaries must match the pinned client. |
| 02 | Semantic DOM first. The optional local VLM targets Apply when its role is unavailable. | Always send images | Saves calls but adds two interaction paths and a fixture-specific target check. |
| 03 | Models select a typed scenario and numeric ceiling. | Free-form tool generation | Smaller attack surface and less flexibility. |
| 04 | Compare actual table rows and form state using deterministic assertions. | Ask the planner to grade itself | Stable evidence requires task-specific oracles. |
| 05 | Intercept all browser traffic, block service workers and use a separate Linux desktop service. | Automate the operator's OS | The fixture perimeter cannot generalize to arbitrary sites. Shared desktop service needs per-run isolation before expansion. |
| 06 | SQL primary key carries the idempotency key and the worker records write intent before action. | Retry every failure | Ambiguous writes require review. Exactly-once external delivery is not guaranteed. |
| 07 | One scheduler and two jobs use SQL state for queueing and restart. | Celery with external broker | Easy Windows startup, but no multi-replica claiming. Add leases, fencing and an outbox before scaling. |
| 08 | Replay the verified safe prefix in a new disposable browser. | Serialize a live browser process | Cheap for short fixtures. Cannot replay arbitrary real-world side effects. |
| 09 | Reserve a conservative token envelope and optionally cache validated free local plans in Redis for five minutes. | Always recompute | Shorter warm latency at risk of stale selection. Rates are operator inputs. |
| 10 | SSE sends complete snapshots. | Bidirectional WebSockets with deltas | Simple reconnect, high bandwidth as evidence grows. Move screenshots to object storage and send references for larger jobs. |
| 11 | A static build uses the same loopback origin as the API. | Separate Node server | Removes a runtime and CORS setup, with no server rendering at request time. |
| 12 | Linear workflows allow optional gates, waits and checks before the final step. | General graph interpreter | Makes policy validation tractable while preventing custom branching. |
