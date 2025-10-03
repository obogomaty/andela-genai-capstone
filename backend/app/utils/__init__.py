from uuid import uuid4
from datetime import datetime, timezone

from .file import compute_file_hash
from .input_cleanup import clean_input
from .prompt_injection_defence import (
    basic_prompt_injection_detection,
    advanced_prompt_injection_detection,
)

__all__ = [
    "clean_input",
    "compute_file_hash",
    "generate_uuid",
    "basic_prompt_injection_detection",
    "advanced_prompt_injection_detection",
]


def generate_uuid():
    return str(uuid4())


def convert_to_utc(ts: datetime | None) -> datetime | None:
    """Convert a datetime to UTC timezone."""
    if ts is None:
        return None

    if ts.tzinfo is not None:
        return ts.astimezone(timezone.utc)
    else:
        return ts.replace(tzinfo=timezone.utc)
