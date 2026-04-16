# Demo_project

A Python Flask demo application with full **Datadog** observability: APM tracing, structured JSON logging, and custom DogStatsD metrics.

---

## Features

| Capability | Implementation |
|---|---|
| **APM / Distributed Tracing** | `ddtrace` + `ddtrace-run`, `patch_all()` |
| **Structured Logging** | JSON formatter that injects `dd.trace_id` / `dd.span_id` |
| **Custom Metrics** | DogStatsD counters, gauges, histograms, and timers |
| **Unified Service Tagging** | `DD_SERVICE`, `DD_ENV`, `DD_VERSION` on every telemetry signal |
| **Container support** | Dockerfile + docker-compose with Datadog Agent sidecar |

---

## Project layout

```
.
├── app.py                  # Flask application (tracing, logging, metrics)
├── requirements.txt        # Python dependencies
├── Dockerfile              # Production container image
├── docker-compose.yml      # App + Datadog Agent sidecar
├── .env.example            # Environment variable template
├── tests/
│   └── test_app.py         # Pytest smoke tests
└── .github/
    └── workflows/
        └── ci.yml          # GitHub Actions CI (lint, test, Docker build)
```

---

## Prerequisites

- Python 3.12+
- Docker & Docker Compose (for the full stack with the Agent)
- A [Datadog account](https://www.datadoghq.com/) and API key (for live telemetry)

---

## Quick start (local, no Agent)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # edit as needed

# Run without ddtrace-run (tracing is still instrumented but Agent is optional)
python app.py
```

The server starts on `http://localhost:5000`.

---

## Quick start (full stack with Datadog Agent)

```bash
cp .env.example .env
# Set DD_API_KEY in .env to your Datadog API key

docker compose up --build
```

The app is available on `http://localhost:5000`. Traces, logs, and metrics will
appear in your Datadog account under the `demo-app` service.

---

## API endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/` | Service info + health |
| `GET` | `/health` | Liveness probe |
| `GET` | `/users` | List all users |
| `GET` | `/users/<id>` | Fetch one user (404 on unknown ID) |
| `GET` | `/process` | Simulate variable-latency work |
| `GET` | `/error` | Trigger a sample error (500) |

---

## Datadog signals

### APM Traces

Every incoming HTTP request and the `/process` span are automatically traced.
Open **APM → Services → demo-app** in Datadog to explore flame graphs.

### Metrics

| Metric | Type | Description |
|---|---|---|
| `demo_app.requests.total` | Counter | Total HTTP requests by endpoint + status |
| `demo_app.requests.duration_ms` | Histogram | Request latency |
| `demo_app.page.views` | Counter | Root-path views |
| `demo_app.users.active` | Gauge | Number of active users returned |
| `demo_app.users.not_found` | Counter | 404 responses for user lookups |
| `demo_app.process.duration` | Timer | `/process` task latency |
| `demo_app.errors.total` | Counter | Application errors by type |

All metrics carry `env:` and `service:` tags for filtering in dashboards.

### Logs

Logs are emitted as JSON to stdout with `dd.trace_id` and `dd.span_id` fields
so they are automatically correlated with APM traces in the Datadog Log Explorer.

---

## Environment variables

| Variable | Default | Description |
|---|---|---|
| `DD_AGENT_HOST` | `localhost` | Datadog Agent hostname |
| `DD_TRACE_AGENT_PORT` | `8126` | APM trace receiver port |
| `DD_DOGSTATSD_PORT` | `8125` | DogStatsD UDP port |
| `DD_SERVICE` | `demo-app` | Service name tag |
| `DD_ENV` | `development` | Environment tag |
| `DD_VERSION` | `1.0.0` | Version tag |
| `DD_LOGS_INJECTION` | `true` | Auto-inject trace IDs into logs |
| `DD_API_KEY` | — | Datadog API key (Agent only) |
| `PORT` | `5000` | Flask listen port |
| `FLASK_DEBUG` | `false` | Enable Flask debug mode |

---

## Running tests

```bash
pip install pytest
pytest tests/ -v
```

---

## CI/CD

GitHub Actions runs on every push and pull request:

1. **Lint & Test** — installs dependencies, runs `pytest`
2. **Docker build** — builds the production image (runs after tests pass)
