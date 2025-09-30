from uuid import uuid4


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
