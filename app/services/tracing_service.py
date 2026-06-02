"""
Tracing Service: Centralized workflow tracing and telemetry.
Wraps OpenAI tracing utilities and provides structured telemetry events.
"""
import time
from dataclasses import dataclass, field
from typing import Any

from app.utils.logging import setup_logger
from app.services.openai_service import gen_trace_id, flush_traces

logger = setup_logger("tracing_service")


@dataclass
class SpanRecord:
    name: str
    trace_id: str
    started_at: float = field(default_factory=time.time)
    ended_at: float | None = None
    metadata: dict = field(default_factory=dict)

    @property
    def duration_ms(self) -> float | None:
        if self.ended_at is None:
            return None
        return (self.ended_at - self.started_at) * 1000


class WorkflowTracer:
    """
    Provides per-workflow trace management with spans, events, and metrics.
    """

    def __init__(self, workflow_name: str):
        self.workflow_name = workflow_name
        self.trace_id = gen_trace_id()
        self.spans: list[SpanRecord] = []
        self.events: list[dict] = []
        self._active_spans: dict[str, SpanRecord] = {}
        logger.info(f"[Tracer] New trace for '{workflow_name}' | ID={self.trace_id}")

    def start_span(self, name: str, metadata: dict | None = None) -> str:
        """Start a new span and return its name (used as ID)."""
        span = SpanRecord(name=name, trace_id=self.trace_id, metadata=metadata or {})
        self._active_spans[name] = span
        logger.debug(f"[Trace:{self.trace_id}] Span START: {name}")
        return name

    def end_span(self, name: str, result: Any = None):
        """End a span and record its result."""
        span = self._active_spans.pop(name, None)
        if span:
            span.ended_at = time.time()
            span.metadata["result_preview"] = str(result)[:100] if result else None
            self.spans.append(span)
            logger.debug(f"[Trace:{self.trace_id}] Span END: {name} ({span.duration_ms:.1f}ms)")

    def log_event(self, event_type: str, data: dict):
        """Log a structured event within the trace."""
        event = {"type": event_type, "trace_id": self.trace_id, "timestamp": time.time(), **data}
        self.events.append(event)
        logger.info(f"[Trace:{self.trace_id}] Event: {event_type} | {data}")

    def finalize(self):
        """Finalize and flush the trace."""
        flush_traces()
        logger.info(
            f"[Tracer] Finalized '{self.workflow_name}' | {len(self.spans)} spans, "
            f"{len(self.events)} events | ID={self.trace_id}"
        )

    def to_dict(self) -> dict:
        return {
            "trace_id": self.trace_id,
            "workflow": self.workflow_name,
            "spans": [
                {
                    "name": s.name,
                    "duration_ms": s.duration_ms,
                    "metadata": s.metadata,
                }
                for s in self.spans
            ],
            "events": self.events,
        }
