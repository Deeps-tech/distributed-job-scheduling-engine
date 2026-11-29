# PulseQueue — Distributed Job Scheduling & Execution Engine

PulseQueue is a distributed background job scheduling and execution platform built to demonstrate backend engineering, asynchronous processing, reliability, and distributed system design.

It allows clients to submit jobs through a REST API, schedule and prioritize workloads, execute them using independent workers, and monitor their lifecycle through a web dashboard.

## Features

- REST API for job submission and management
- User authentication and protected endpoints
- Persistent job storage using PostgreSQL
- Redis Streams for job delivery
- Independent scheduler and worker processes
- Priority-based job processing
- Job lifecycle tracking
- Retry and attempt tracking
- Job cancellation
- Execution logs and results
- Dashboard for monitoring workloads
- Docker-based deployment
- Automated API tests

## Architecture

```mermaid
flowchart TB
    Client[Client / Web Dashboard]
    API[FastAPI REST API]
    DB[(PostgreSQL)]
    Scheduler[Scheduler Service]
    Redis[(Redis Streams)]
    Worker1[Worker 1]
    Worker2[Worker 2]
<<<<<<< HEAD

    Client --> API
    API --> DB
    Scheduler --> DB
    Scheduler --> Redis
    Redis --> Worker1
    Redis --> Worker2
    Worker1 --> DB
    Worker2 --> DB
    API --> Client
```

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Message Queue | Redis Streams |
| ORM | SQLAlchemy |
| Authentication | JWT |
| API Documentation | Swagger / OpenAPI |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| Frontend | Web dashboard |
| Load Testing | k6 |

## Project Structure

```text
distributed-job-engine-full/
├── app/
│   ├── api/
│   ├── cli/
│   ├── core/
│   ├── models/
│   ├── services/
│   ├── main.py
│   └── schemas.py
├── frontend/
├── loadtest/
├── tests/
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── docker-compose.full.yml
├── requirements.txt
└── README.md
```

## Run Locally

### Prerequisites

- Python 3.12
- Docker Desktop
- Git

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/distributed-job-scheduling-engine.git
cd distributed-job-scheduling-engine
```

### 2. Configure environment variables

```bash
copy .env.example .env
```

Update `.env` with your local configuration if required.

### 3. Start the application

```bash
docker compose -f docker-compose.yml -f docker-compose.full.yml up --build -d
```

### 4. Open the API documentation

Visit:

http://localhost:8000/docs

### 5. Open the dashboard

Start the frontend using the instructions in the `frontend` directory.

## Run Tests

Activate your Python virtual environment and execute:

```bash
python -m pytest -v
```

## API Overview

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/register` | Register a user |
| POST | `/auth/token` | Authenticate |
| POST | `/jobs/` | Submit a job |
| GET | `/jobs/` | List jobs |
| GET | `/jobs/{job_id}` | Retrieve job details |
| POST | `/jobs/{job_id}/cancel` | Cancel a job |

Refer to Swagger documentation for request schemas and additional endpoints.

## Engineering Goals

This project explores:

- Asynchronous job execution
- Distributed worker architecture
- Queue-based communication
- Database-backed job state
- Failure handling and retries
- API design and authentication
- Containerized development
- Automated testing
- System observability

## Future Improvements

- Dead-letter queue management
- Worker heartbeat and recovery
- Idempotent job execution
- Advanced scheduling policies
- Metrics and monitoring
- CI/CD pipeline
- Cloud deployment

## Author

Deepak Ramamoorthy  
B.Tech — Computer Science and Engineering (AI & ML)
=======

    Client --> API
    API --> DB
    Scheduler --> DB
    Scheduler --> Redis
    Redis --> Worker1
    Redis --> Worker2
    Worker1 --> DB
    Worker2 --> DB
    API --> Client
```

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Message Queue | Redis Streams |
| ORM | SQLAlchemy |
| Authentication | JWT |
| API Documentation | Swagger / OpenAPI |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| Frontend | Web dashboard |
| Load Testing | k6 |

## Project Structure

```text
distributed-job-engine-full/
├── app/
│   ├── api/
│   ├── cli/
│   ├── core/
│   ├── models/
│   ├── services/
│   ├── main.py
│   └── schemas.py
├── frontend/
├── loadtest/
├── tests/
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── docker-compose.full.yml
├── requirements.txt
└── README.md
```

## Run Locally

### Prerequisites

- Python 3.12
- Docker Desktop
- Git

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/distributed-job-scheduling-engine.git
cd distributed-job-scheduling-engine
```

### 2. Configure environment variables

```bash
copy .env.example .env
```

Update `.env` with your local configuration if required.

### 3. Start the application

```bash
docker compose -f docker-compose.yml -f docker-compose.full.yml up --build -d
```

### 4. Open the API documentation

Visit:

http://localhost:8000/docs

### 5. Open the dashboard

Start the frontend using the instructions in the `frontend` directory.

## Run Tests

Activate your Python virtual environment and execute:

```bash
python -m pytest -v
```

## API Overview

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/register` | Register a user |
| POST | `/auth/token` | Authenticate |
| POST | `/jobs/` | Submit a job |
| GET | `/jobs/` | List jobs |
| GET | `/jobs/{job_id}` | Retrieve job details |
| POST | `/jobs/{job_id}/cancel` | Cancel a job |

Refer to Swagger documentation for request schemas and additional endpoints.

## Engineering Goals

This project explores:

- Asynchronous job execution
- Distributed worker architecture
- Queue-based communication
- Database-backed job state
- Failure handling and retries
- API design and authentication
- Containerized development
- Automated testing
- System observability

## Future Improvements

- Dead-letter queue management
- Worker heartbeat and recovery
- Idempotent job execution
- Advanced scheduling policies
- Metrics and monitoring
- CI/CD pipeline
- Cloud deployment

## Author

Deepak Ramamoorthy  
B.Tech — Computer Science and Engineering (AI & ML)

>>>>>>> 94cbff077b2a2511725102c7df9a0ab62d6fba1a
