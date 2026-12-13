# Security review

**Scope** — local single-operator fixture lab. Never expose the API, Grafana, VNC or model service to untrusted networks.

- Input goes through Pydantic with unknown fields forbidden. No agent-supplied path, shell program or URL is accepted. Playwright routes only fulfill the local fixture. No user browser profile is used.
- External page content does not enter the planner. The injection scenario records denial of a known fixture string. It is not a general prompt injection detector. Vision responses must be points, and the worker rechecks screenshot equality and the permitted target before clicking.
- Writes require explicit approval. A persisted intent prevents blind replay. A rejected request and a stopped run have distinct outcomes. A stop cannot undo a write already issued.
- Host checks, same-origin request checks and a custom POST header reduce accidental browser cross-origin calls. They provide no authentication against a local process. No RBAC or tenant isolation is present.
- Provider credentials are read from server environment variables. A keyword filter rejects some obvious secrets. Goals, screenshots and reports persist in cleartext locally. Do not use personal data, real credentials or real CRM records. No comprehensive redaction, retention or deletion controls exist.
- Compose publishes ports to loopback. Browser and API share a container with outbound access. The desktop uses an internal network, a fixed RPC and read-only viewer. Verify network isolation including published noVNC reachability and X11 configuration before use. The desktop instance is shared across jobs. A lock serializes writes.
- Allowlists for service endpoints are operator configuration. Costs rely on supplied rates. A local flag on a remote endpoint defeats local-only intent. Validate registry origins before deployment. Cloud providers may charge for failed requests.
- Harden with authenticated sessions, TLS, fine-grained authorization, immutable audit logs, per-run container isolation, network policy, encrypted artifact stores, deletion schedules and failure drills.
