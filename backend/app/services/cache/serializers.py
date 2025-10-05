import json
from typing import Any


def serialize_json(obj: Any) -> bytes:
    """Serialize any JSON-serializable object."""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def deserialize_json(data: bytes) -> Any:
    """Deserialize JSON bytes."""
    return json.loads(data.decode("utf-8"))
