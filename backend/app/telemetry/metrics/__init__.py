from .ai import (
    init_ai_metrics,
    record_ai_request,
    record_quota_exhaustion,
    record_ai_error,
)
from .document_indexing import (
    init_document_indexing_metrics,
    record_document_indexing_start,
    record_document_indexing_success,
    record_document_indexing_failure,
)


def init_metrics():
    init_ai_metrics()
    init_document_indexing_metrics()


__all__ = [
    # AI metrics
    "record_ai_request",
    "record_quota_exhaustion",
    "record_ai_error",
    # Document indexing metrics
    "record_document_indexing_start",
    "record_document_indexing_success",
    "record_document_indexing_failure",
    # Init
    "init_metrics",
]
