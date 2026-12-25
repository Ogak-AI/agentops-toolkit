from __future__ import annotations
import json, logging, time
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, Dict, Generator, List

logging.basicConfig(level=logging.INFO, format="%(message)s")
_log = logging.getLogger("agentops")

class _Logger:
    def info(self, event: str, **kw: Any) -> None:
        _log.info(json.dumps({"event": event, **kw}))
    def warning(self, event: str, **kw: Any) -> None:
        _log.warning(json.dumps({"event": event, **kw}))
    def error(self, event: str, **kw: Any) -> None:
        _log.error(json.dumps({"event": event, **kw}))

logger = _Logger()

@dataclass
class MetricEvent:
    name: str
    value: float
    tags: Dict[str, str] = field(default_factory=dict)

class MetricsSink:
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
    start = time.perf_counter()
    logger.info("span.start", span=name, **tags)
    try:
        yield
        metrics.emit("span.duration_ms", (time.perf_counter() - start) * 1000, span=name, **tags)
        logger.info("span.ok", span=name, **tags)
    except Exception as exc:
        metrics.emit("span.error", 1, span=name, **tags)
        logger.error("span.error", span=name, error=str(exc), **tags)
        raise
