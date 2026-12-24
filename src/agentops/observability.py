"""Lightweight production-oriented observability.

In a real system this would push to Datadog / Prometheus / OpenTelemetry.
Here we use structured logging + an in-memory metrics sink so the
"watch it in production" part is visible and testable.
"""

from __future__ import annotations

import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, Dict, Generator, List

import structlog

structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(20),  # INFO+
)

logger = structlog.get_logger()


@dataclass
class MetricEvent:
    name: str
    value: float
    tags: Dict[str, str] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)


class MetricsSink:
    """Simple in-memory sink – replace with real backend in production."""

    def __init__(self) -> None:
        self.events: List[MetricEvent] = []

    def emit(self, name: str, value: float = 1.0, **tags: str) -> None:
        self.events.append(MetricEvent(name=name, value=value, tags=tags))

    def summary(self) -> Dict[str, Any]:
        counts: Dict[str, int] = {}
        for e in self.events:
            counts[e.name] = counts.get(e.name, 0) + 1
        return {"total_events": len(self.events), "by_name": counts}


metrics = MetricsSink()


@contextmanager
def span(name: str, **tags: str) -> Generator[None, None, None]:
    """Minimal span for timing + correlation."""
    start = time.perf_counter()
    logger.info("span.start", span=name, **tags)
    try:
        yield
        duration_ms = (time.perf_counter() - start) * 1000
        metrics.emit("span.duration_ms", duration_ms, span=name, **tags)
        logger.info("span.ok", span=name, duration_ms=round(duration_ms, 2), **tags)
    except Exception as exc:
        duration_ms = (time.perf_counter() - start) * 1000
        metrics.emit("span.error", 1, span=name, **tags)
        logger.error(
            "span.error",
            span=name,
            error=str(exc),
            duration_ms=round(duration_ms, 2),
            **tags,
        )
        raise
