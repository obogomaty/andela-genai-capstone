import json
from typing import Any, override
from datetime import datetime

from loguru import logger


class DateTimeEncoder(json.JSONEncoder):
    @override
    def default(self, o: Any):
        if isinstance(o, datetime):
            return o.isoformat()
        return super().default(o)


def serialize_json(obj: Any) -> bytes:
    """Serialize any JSON-serializable object."""
    logger.debug(f"Serializing object of typee {type(obj)}")

    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), cls=DateTimeEncoder).encode(
        "utf-8"
    )


def deserialize_json(data: bytes) -> Any:
    """Deserialize JSON bytes."""
    logger.debug(f"Deserializing object of type {type(data)}")

    return json.loads(data.decode("utf-8"))
