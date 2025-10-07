from opentelemetry import metrics

_meter: metrics.Meter | None = None


def get_meter() -> metrics.Meter:
    global _meter

    if _meter is None:
        _meter = metrics.get_meter("ai.service")

    return _meter
