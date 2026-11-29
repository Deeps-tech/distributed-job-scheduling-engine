# Distributed Job Scheduling & Execution Engine (Full Planned Codebase)

## Features in this repository
REST API, PostgreSQL persistence, Redis Streams, priority-aware due-job scheduler,
worker consumer group, allow-listed task handlers, bounded exponential retry,
dead-letter stream, cancellation request, job logs, idempotency key, JWT registration/login,
stale-running-job recovery command, Docker Compose and API tests.

## Windows local setup
1. Copy `.env.example` to `.env`. Change `JWT_SECRET`; align DB credentials with your existing Compose setup.
2. Activate your venv, then run `python -m pip install -r requirements.txt`.
3. Start DB/Redis: `docker compose up -d`.
4. Initialize tables: `python -c "from app.core.database import Base,engine; import app.models; Base.metadata.create_all(bind=engine)"`.
5. Start API: `python -m uvicorn app.main:app --reload`.
6. Start scheduler in another terminal: `python -m app.services.scheduler`.
7. Start worker in another terminal: `python -m app.services.worker`.
8. Swagger: http://127.0.0.1:8000/docs

## Full Docker mode
`docker compose -f docker-compose.yml -f docker-compose.full.yml up --build`
(For local Docker Compose, scale workers with `docker compose -f docker-compose.yml -f docker-compose.full.yml up --build --scale worker=3`.)

## Tests
`python -m pytest -v`

The API tests use in-memory SQLite. The status PATCH endpoint is included for API verification and local/admin use; in a production deployment, restrict manual state transitions.

## k6
Install k6, then run `k6 run loadtest/jobs.js`.

## Important engineering notes / remaining hardening
This is a complete learning-project implementation baseline, not a production-certified scheduler. Redis Streams delivery is at-least-once; handlers must be idempotent. For production, add Alembic migrations, robust pending-message reclaim with XAUTOCLAIM, process-enforced timeouts, owner-required auth/tenant isolation, rate limiting, metrics/tracing, and test the Compose topology. API permits anonymous local development; JWT registration/login is included. Do not expose Redis/Postgres ports publicly or use sample secrets in production.
