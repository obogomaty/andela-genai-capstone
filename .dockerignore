ARG BASE_IMAGE=python:3.13-slim

# ===============================
# Stage 1: Builder
# ===============================
FROM ${BASE_IMAGE} AS builder

WORKDIR /app

# Copy backend dependency files
COPY pyproject.toml uv.lock .
COPY common/pyproject.toml ./common/
COPY backend/pyproject.toml ./backend/

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
RUN uv sync --frozen --no-dev --package backend



# ===============================
# Stage 2: Production Image
# ===============================
FROM ${BASE_IMAGE} AS production

# Set environment variables
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    PYTHONGC="1" \
    PYTHONMALLOC="debug"

# Configure Python memory limits and GC thresholds
ENV PYTHONHASHSEED=random \
    PYTHONASYNCIODEBUG=0 \
    MALLOC_TRIM_THRESHOLD_=65536 \
    MALLOC_MMAP_THRESHOLD_=65536

# Create a non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser

WORKDIR /app

COPY --from=builder /app/.venv .venv
COPY backend/app .

# Create necessary runtime directories with proper permissions
RUN mkdir -p /app/data/uploads /app/logs && \
    chown -R appuser:appuser /app && \
    chmod 755 /app/logs

# Switch to non-root user
USER appuser

EXPOSE 8000

# Add health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Set resource limits
CMD ["uvicorn", "app.main:app", \
    "--app-dir", "/", \
    "--host", "0.0.0.0", \
    "--port", "8000", \
    "--workers", "4", \
    "--limit-max-requests", "10000", \
    "--backlog", "2048", \
    "--limit-concurrency", "1000"]
