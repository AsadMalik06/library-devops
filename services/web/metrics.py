import time

from flask import Response, g, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

REQUESTS = Counter("http_requests_total", "HTTP requests", ["service", "endpoint", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Request time", ["service", "endpoint"])


def add_metrics(app, service):
    @app.before_request
    def start():
        g.start = time.time()

    @app.after_request
    def record(response):
        endpoint = request.endpoint or "unknown"
        if endpoint not in ("metrics", "healthz", "readyz"):
            REQUESTS.labels(service, endpoint, response.status_code).inc()
            LATENCY.labels(service, endpoint).observe(time.time() - g.start)
        return response

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}
