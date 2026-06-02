import time
from dataclasses import dataclass, field

from prometheus_client import Counter, Gauge, Histogram, generate_latest


REQUESTS_TOTAL = Counter(
    "gateway_requests_total",
    "Total number of requests processed by the gateway",
    ["method", "route", "status"],
)

RATE_LIMIT_HITS = Counter(
    "gateway_rate_limit_hits_total",
    "Number of requests rejected by rate limiter",
    ["strategy"],
)

AUTH_FAILURES = Counter(
    "gateway_auth_failures_total",
    "Number of failed authentication attempts",
    ["reason"],
)

REQUEST_LATENCY = Histogram(
    "gateway_request_duration_seconds",
    "Request latency in seconds",
    ["method", "route"],
)

ACTIVE_CONNECTIONS = Gauge(
    "gateway_active_connections",
    "Number of active proxy connections",
)


@dataclass
class MetricsSnapshot:
    total_requests: int = 0
    rate_limit_hits: int = 0
    auth_failures: int = 0
    requests_by_route: dict[str, int] = field(default_factory=dict)
    requests_by_status: dict[str, int] = field(default_factory=dict)


class MetricsCollector:
    def __init__(self) -> None:
        self._snapshot = MetricsSnapshot()

    def record_request(self, method: str, route: str, status: int, duration: float) -> None:
        status_label = str(status)
        REQUESTS_TOTAL.labels(method=method, route=route, status=status_label).inc()
        REQUEST_LATENCY.labels(method=method, route=route).observe(duration)

        self._snapshot.total_requests += 1
        self._snapshot.requests_by_route[route] = self._snapshot.requests_by_route.get(route, 0) + 1
        self._snapshot.requests_by_status[status_label] = (
            self._snapshot.requests_by_status.get(status_label, 0) + 1
        )

    def record_rate_limit(self, strategy: str) -> None:
        RATE_LIMIT_HITS.labels(strategy=strategy).inc()
        self._snapshot.rate_limit_hits += 1

    def record_auth_failure(self, reason: str) -> None:
        AUTH_FAILURES.labels(reason=reason).inc()
        self._snapshot.auth_failures += 1

    def get_snapshot(self) -> MetricsSnapshot:
        return self._snapshot

    @staticmethod
    def prometheus_metrics() -> bytes:
        return generate_latest()


metrics_collector = MetricsCollector()


class RequestTimer:
    def __init__(self) -> None:
        self.start = time.perf_counter()

    @property
    def elapsed(self) -> float:
        return time.perf_counter() - self.start
