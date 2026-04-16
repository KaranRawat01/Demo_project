import logging
import os
import random
import time

from datadog import initialize, statsd
from ddtrace import tracer, patch_all
from flask import Flask, jsonify, request

# Patch all supported integrations (requests, logging, etc.)
patch_all()

# ---------------------------------------------------------------------------
# Datadog initialisation
# ---------------------------------------------------------------------------
DD_AGENT_HOST = os.getenv("DD_AGENT_HOST", "localhost")
DD_AGENT_PORT = int(os.getenv("DD_DOGSTATSD_PORT", 8125))
DD_SERVICE = os.getenv("DD_SERVICE", "demo-app")
DD_ENV = os.getenv("DD_ENV", "development")
DD_VERSION = os.getenv("DD_VERSION", "1.0.0")

initialize(
    statsd_host=DD_AGENT_HOST,
    statsd_port=DD_AGENT_PORT,
)

tracer.configure(
    hostname=DD_AGENT_HOST,
    port=int(os.getenv("DD_TRACE_AGENT_PORT", 8126)),
)

# ---------------------------------------------------------------------------
# Structured JSON logging compatible with Datadog Log Management
# ---------------------------------------------------------------------------
class DatadogJSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        import json

        span = tracer.current_span()
        log_entry = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "service": DD_SERVICE,
            "env": DD_ENV,
            "version": DD_VERSION,
        }
        if span:
            log_entry["dd.trace_id"] = str(span.trace_id)
            log_entry["dd.span_id"] = str(span.span_id)
        if record.exc_info:
            log_entry["error.stack"] = self.formatException(record.exc_info)
        return json.dumps(log_entry)


handler = logging.StreamHandler()
handler.setFormatter(DatadogJSONFormatter())
logging.basicConfig(level=logging.INFO, handlers=[handler])
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Flask application
# ---------------------------------------------------------------------------
app = Flask(__name__)


def _track_request_metrics(endpoint: str, status_code: int, duration_ms: float) -> None:
    tags = [
        f"endpoint:{endpoint}",
        f"status:{status_code}",
        f"service:{DD_SERVICE}",
        f"env:{DD_ENV}",
    ]
    statsd.increment("demo_app.requests.total", tags=tags)
    statsd.histogram("demo_app.requests.duration_ms", duration_ms, tags=tags)


@app.before_request
def _start_timer():
    request._start_time = time.perf_counter()


@app.after_request
def _record_metrics(response):
    duration_ms = (time.perf_counter() - request._start_time) * 1000
    _track_request_metrics(
        endpoint=request.endpoint or "unknown",
        status_code=response.status_code,
        duration_ms=duration_ms,
    )
    return response


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    logger.info("index endpoint called")
    statsd.increment("demo_app.page.views", tags=[f"env:{DD_ENV}"])
    return jsonify(
        service=DD_SERVICE,
        env=DD_ENV,
        version=DD_VERSION,
        status="ok",
    )


@app.route("/health")
def health():
    return jsonify(status="healthy"), 200


@app.route("/users")
def list_users():
    """Return a fake list of users and emit a gauge for active user count."""
    users = [
        {"id": 1, "name": "Alice"},
        {"id": 2, "name": "Bob"},
        {"id": 3, "name": "Charlie"},
    ]
    statsd.gauge("demo_app.users.active", len(users), tags=[f"env:{DD_ENV}"])
    logger.info("Listed %d users", len(users))
    return jsonify(users=users)


@app.route("/users/<int:user_id>")
def get_user(user_id: int):
    """Fetch a single user. Returns 404 for unknown IDs."""
    users = {
        1: {"id": 1, "name": "Alice"},
        2: {"id": 2, "name": "Bob"},
        3: {"id": 3, "name": "Charlie"},
    }
    user = users.get(user_id)
    if user is None:
        logger.warning("User %d not found", user_id)
        statsd.increment("demo_app.users.not_found", tags=[f"env:{DD_ENV}"])
        return jsonify(error="user not found"), 404

    logger.info("Fetched user %d", user_id)
    return jsonify(user=user)


@app.route("/process")
def process():
    """Simulate a variable-latency background task and emit timing metrics."""
    with tracer.trace("demo_app.process", service=DD_SERVICE, resource="process"):
        delay = random.uniform(0.05, 0.5)
        time.sleep(delay)
        logger.info("Processing completed in %.3fs", delay)
        statsd.timing("demo_app.process.duration", delay * 1000, tags=[f"env:{DD_ENV}"])
    return jsonify(duration_seconds=round(delay, 3))


@app.route("/error")
def trigger_error():
    """Intentionally raise an exception to demonstrate error tracking."""
    try:
        raise ValueError("Intentional demo error for Datadog error tracking")
    except ValueError as exc:
        logger.exception("Caught demo error: %s", exc)
        statsd.increment(
            "demo_app.errors.total",
            tags=[f"env:{DD_ENV}", "error_type:ValueError"],
        )
        return jsonify(error=str(exc)), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    logger.info("Starting %s on port %d (debug=%s)", DD_SERVICE, port, debug)
    app.run(host="0.0.0.0", port=port, debug=debug)
