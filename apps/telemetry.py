import json
from collections import deque
from threading import Lock

from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    SpanExporter,
    SpanExportResult,
)
from prometheus_client import Histogram

latency = Histogram("nexus_duration_seconds", "Run duration including controls")


class Buffer(SpanExporter):
    def __init__(self) -> None:
        self.rows: deque[str] = deque(maxlen=150)
        self.lock = Lock()

    def export(self, spans):
        with self.lock:
            self.rows.extend(s.to_json() for s in spans)
        return SpanExportResult.SUCCESS

    def snapshot(self):
        with self.lock:
            return [json.loads(v) for v in self.rows]


buffer = Buffer()
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(buffer))
tracer = provider.get_tracer("nexus")
