from opentelemetry import metrics, trace
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.metrics.export import (
    MetricReader,
    ConsoleMetricExporter,
    PeriodicExportingMetricReader,
)
from opentelemetry.exporter.prometheus import PrometheusMetricReader
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.trace.export import ConsoleSpanExporter

from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter

from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncEngine

from loguru import logger
from app.config import AppSettings
from .metrics import init_metrics

import os


def setup(settings: AppSettings, app: FastAPI, engine: AsyncEngine):
    logger.info("Setting up telemetry")
    resource = Resource(
        attributes={
            "service.name": "study-ai",
            "service.version": settings.APP_VERSION,
            "env": settings.APP_ENV,
        }
    )

    enabled_traces_exporters = os.getenv("OTEL_TRACES_EXPORTER", "").split(",")
    enabled_metrics_exporters = os.getenv("OTEL_METRICS_EXPORTER", "").split(",")

    logger.debug("OTEL_TRACES_EXPORTER=" + os.getenv("OTEL_TRACES_EXPORTER", ""))
    metric_readers: list[MetricReader] = []

    no_explicit_metrics_exporters = len(enabled_metrics_exporters) == 0
    if "prometheus" in enabled_metrics_exporters or no_explicit_metrics_exporters:
        metric_readers.append(PrometheusMetricReader())
    if "otlp" in enabled_metrics_exporters or no_explicit_metrics_exporters:
        metric_readers.append(PeriodicExportingMetricReader(OTLPMetricExporter()))
    if "console" in enabled_metrics_exporters or no_explicit_metrics_exporters:
        metric_readers.append(PeriodicExportingMetricReader(ConsoleMetricExporter()))

    metric_provider = MeterProvider(metric_readers=metric_readers, resource=resource)
    metrics.set_meter_provider(metric_provider)

    enabled_traces_exporters = os.getenv("OTEL_TRACES_EXPORTER", "").split(",")
    no_explicit_traces_exporters = len(enabled_traces_exporters) == 0

    tracer_provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(tracer_provider)

    if "console" in enabled_traces_exporters or no_explicit_traces_exporters:
        tracer_provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))

    if "otlp" in enabled_traces_exporters or no_explicit_traces_exporters:
        otlp_trace_exporter = OTLPSpanExporter()
        tracer_provider.add_span_processor(BatchSpanProcessor(otlp_trace_exporter))

    init_metrics()

    FastAPIInstrumentor.instrument_app(app)
    SQLAlchemyInstrumentor().instrument(engine=engine.sync_engine)

    logger.info("Telemetry setup complete")
