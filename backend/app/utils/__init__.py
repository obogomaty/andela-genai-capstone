import hashlib
from uuid import uuid4

from fastapi import UploadFile


def compute_file_hash(file: UploadFile, algo: str = "sha256", chunk_size: int = 4096):
    """Compute hash of an uploaded file-like object."""
    h = hashlib.new(algo)
    _ = file.file.seek(0)
    while chunk := file.file.read(chunk_size):
        h.update(chunk)
    _ = file.file.seek(0)

    return h.hexdigest()


def generate_uuid():
    return str(uuid4())
