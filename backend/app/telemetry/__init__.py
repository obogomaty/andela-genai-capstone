import opentelemetry as otel

from .config import setup

__all__ = ["setup", "shutdown"]


def shutdown():
    try:
        otel.metrics.get_meter_provider().shutdown()
    except Exception:
        pass

    try:
        otel.trace.get_tracer_provider().shutdown()
    except Exception:
        pass
