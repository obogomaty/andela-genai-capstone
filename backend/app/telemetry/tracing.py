from contextlib import contextmanager

from opentelemetry import trace
from opentelemetry.trace import Span
from opentelemetry.util.types import Attributes

tracer = trace.get_tracer("ai.service")


@contextmanager
def trace_ai_operation(operation_name: str, attributes: Attributes | None = None):
    """Context manager for AI operations (LLM calls, agent runs)"""
    with tracer.start_as_current_span(operation_name, attributes=attributes or {}) as span:
        try:
            yield span
        except Exception as e:
            span.set_attribute("error", True)
            span.record_exception(e)
            raise


def add_llm_span_attributes(span: Span, model: str, input_tokens: int, output_tokens: int):
    span.set_attributes(
        {
            "llm.model": model,
            "llm.input_tokens": input_tokens,
            "llm.output_tokens": output_tokens,
            "llm.total_tokens": input_tokens + output_tokens,
        }
    )
