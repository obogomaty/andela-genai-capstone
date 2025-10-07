from opentelemetry.metrics import Counter, Histogram, UpDownCounter
from .base import get_meter

document_indexing_requests_counter: Counter | None = None
document_indexing_failures_counter: Counter | None = None
document_indexing_duration_histogram: Histogram | None = None
document_indexing_queue_size: UpDownCounter | None = None


def init_document_indexing_metrics():
    """Initialize document indexing metrics."""
    global \
        document_indexing_requests_counter, \
        document_indexing_failures_counter, \
        document_indexing_duration_histogram, \
        document_indexing_queue_size

    _meter = get_meter()

    document_indexing_requests_counter = _meter.create_counter(
        name="document.indexing.requests",
        description="Total document indexing requests",
    )

    document_indexing_failures_counter = _meter.create_counter(
        name="document.indexing.failures",
        description="Failed document indexing operations",
    )

    document_indexing_duration_histogram = _meter.create_histogram(
        name="document.indexing.duration",
        unit="s",
        description="End-to-end document indexing duration",
    )

    document_indexing_queue_size = _meter.create_up_down_counter(
        name="document.indexing.queue.size",
        description="Current number of documents in indexing queue",
    )


def record_document_indexing_start(file_type: str):
    """Call when document indexing starts."""
    if document_indexing_queue_size is not None:
        document_indexing_queue_size.add(1, {"file_type": file_type})


def record_document_indexing_success(
    *,
    file_type: str,
    duration_seconds: float,
):
    """Call when document indexing completes successfully."""
    if document_indexing_requests_counter is not None:
        document_indexing_requests_counter.add(1, {"status": "success", "file_type": file_type})

    if document_indexing_duration_histogram is not None:
        document_indexing_duration_histogram.record(duration_seconds, {"file_type": file_type})

    if document_indexing_queue_size is not None:
        document_indexing_queue_size.add(-1, {"file_type": file_type})


def record_document_indexing_failure(
    *,
    file_type: str,
    error_type: str,
):
    """Call when document indexing fails."""
    if document_indexing_requests_counter is not None:
        document_indexing_requests_counter.add(1, {"status": "failure", "file_type": file_type})

    if document_indexing_failures_counter is not None:
        document_indexing_failures_counter.add(
            1, {"error_type": error_type, "file_type": file_type}
        )

    if document_indexing_queue_size is not None:
        document_indexing_queue_size.add(-1, {"file_type": file_type})
