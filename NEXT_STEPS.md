# Continuation handoff

1. Use a Linux machine with Docker or a Windows host with a functioning WSL2 backend. The existing machine requires a virtualization check. Do not restart or modify firmware without separate approval.
2. Run docker compose up --build in a clean checkout. Confirm /api/config, Redis cache behavior and postgres migrations. Execute python scripts/test_desktop.py, inspect noVNC and confirm correct cleanup. Check desktop container networking and dependencies before exposure.
3. Exercise .github/workflows/ci.yml and lab.yml on GitHub after publication is authorized. Add a dedicated database test for multi-worker collisions before any replica increase.
4. Move sessions into disposable workers with controlled egress. Introduce user identities, role checks and an artifact retention model. Add anti-replay approval tokens and link audit events to authenticated identities.
5. Expand the bounded chain compiler into a typed DAG with per-node budgets. Extend hybrid selection to more than Apply with equivalent postconditions. Add isolated agent CRUD, model registry management, localized documentation and manual session takeover.
6. Re-run the listed performance trials under unchanged conditions. Store new runs separately. Do not compare model quality until tasks and policies are matched.
