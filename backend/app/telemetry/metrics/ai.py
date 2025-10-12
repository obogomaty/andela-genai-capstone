from opentelemetry.metrics import Counter, Histogram

from .base import get_meter

tokens_used_counter: Counter | None = None
request_latency_histogram: Histogram | None = None
quota_exceeded_counter: Counter | None = None
ai_error_counter: Counter | None = None
ai_tool_usage_counter: Counter | None = None


def init_ai_metrics():
    global \
        tokens_used_counter, \
        request_latency_histogram, \
        quota_exceeded_counter, \
        ai_error_counter, \
        ai_tool_usage_counter

    _meter = get_meter()

    tokens_used_counter = _meter.create_counter(
        name="ai.tokens.used",
        unit="tokens",
        description="Total tokens consumed by AI requests",
    )

    request_latency_histogram = _meter.create_histogram(
        name="ai.request.duration",
        unit="ms",
        description="AI request latency",
    )

    quota_exceeded_counter = _meter.create_counter(
        name="ai.quota.exceeded",
        unit="{event}",
        description="Count of quota exceeded events",
    )

    ai_error_counter = _meter.create_counter(
        name="ai.errors",
        description="AI request errors",
    )

    ai_tool_usage_counter = _meter.create_counter(
        name="ai.tool.usage",
        description="Count of AI tool usage",
    )


def record_ai_request(
    *,
    total_tokens: int,
    duration_ms: float,
    user_plan: str,
    model: str,
    has_tool_use: bool = False,
):
    if tokens_used_counter is not None:
        print("Tracking token usage")
        tokens_used_counter.add(
            total_tokens,
            {
                "model": model,
                "user_plan": user_plan,
                "has_tool_use": str(has_tool_use).lower(),
            },
        )

    if request_latency_histogram is not None:
        request_latency_histogram.record(duration_ms, {"model": model, "user_plan": user_plan})


def record_quota_exceeded(user_plan: str):
    if quota_exceeded_counter is not None:
        quota_exceeded_counter.add(1, {"user_plan": user_plan})


def record_ai_error(error_type: str, model: str = "unknown"):
    if ai_error_counter is not None:
        ai_error_counter.add(1, {"error_type": error_type, "model": model})
