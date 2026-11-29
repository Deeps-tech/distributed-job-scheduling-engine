# PulseQueue Architecture

## System Components

1. **API Service** — Accepts requests, validates input, authenticates users, and manages job records.
2. **PostgreSQL** — Stores users, job metadata, status, attempts, results, and execution history.
3. **Scheduler** — Identifies jobs ready for execution and dispatches them.
4. **Redis Streams** — Provides queue-based communication between the scheduler and workers.
5. **Worker Services** — Consume jobs and execute the registered task handlers.
6. **Frontend Dashboard** — Displays job status, execution details, and system activity.

## Data Flow

```mermaid
sequenceDiagram
    actor User
    participant API
    participant DB as PostgreSQL
    participant Scheduler
    participant Redis as Redis Streams
    participant Worker

    User->>API: Submit job
    API->>DB: Save job
    API-->>User: Job ID
    Scheduler->>DB: Find ready jobs
    Scheduler->>Redis: Publish job
    Worker->>Redis: Consume job
    Worker->>DB: Update execution status
    Worker->>Worker: Execute handler
    Worker->>DB: Save result and final status
    User->>API: Get job status
    API->>DB: Read job
    API-->>User: Status and result
```
