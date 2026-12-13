# NEXUS architecture

The API owns a bounded asyncio scheduler and serves a static Next export. The queue is a SQL status index. Each run owns a browser process and context. A gate consults persisted control state before an action. Observations contain fixture HTML, accessible names and screenshots. The verifier checks typed outcomes before the next checkpoint. See [decisions](DECISIONS.md) and [runtime modules](IMPLEMENTATION.md).

## System context

```mermaid
flowchart LR
Operator --> Console --> API
API --> Fixtures
API --> Ollama
API -. optional .-> Cloud
```

## Containers

```mermaid
flowchart LR
Operator --> Nexus[FastAPI and static Next export]
Nexus --> Postgres
Nexus --> Redis
Nexus --> Desktop[Xvfb and Tk]
Prometheus --> Nexus
Grafana --> Prometheus
```

## Agent lifecycle

```mermaid
flowchart LR
Queued --> Planning --> Gate --> Action --> Verify --> Checkpoint
Checkpoint -->|more| Gate
Checkpoint -->|done| Success
Verify -->|mismatch| Failed
```

## Model routing

```mermaid
flowchart LR
Request --> Demo --> Template
Request --> Local --> Cache
Cache -->|miss| Ollama
Request --> Cloud --> Budget --> Compatible
Compatible --> Schema
Ollama --> Schema
Schema --> Template
```

## Browser session

```mermaid
flowchart LR
Launch --> Context --> Intercept
Intercept -->|lab.test| Fixture --> Observe --> Snapshot --> Close
Intercept -->|other| Abort
```

## Recovery

```mermaid
flowchart LR
Interruption --> DurableState
DurableState -->|write intent| FailClosed
DurableState -->|safe| NewContext --> Replay --> Gate
```

## Human approval

```mermaid
flowchart LR
Write --> Pending
Pending --> Reject --> Rejected
Pending --> Approve --> Intent --> Execute --> Assert --> Commit
```

## Data model

```mermaid
flowchart LR
Run --> Task
Run --> State
State --> Events --> Evidence
State --> Usage
State --> Audit
State --> Commands
```

## Security boundaries

```mermaid
flowchart LR
Operator -->|loopback| API
API -->|typed plan| Policy --> Context
Context -->|fixture only| Atlas
Policy -->|fixed RPC| Desktop
Atlas -. observations .-> Report
```
