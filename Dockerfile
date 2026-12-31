# =============================================================================
# Stage 1: Builder - install production Python dependencies into an isolated venv
# =============================================================================
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt


# =============================================================================
# Stage 2: Runtime - minimal final image running as a non-root user
# =============================================================================
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    HOST="0.0.0.0" \
    PORT="8000" \
    LOG_LEVEL="info" \
    DATABASE_PATH="/app/data/tasks.db"

WORKDIR /app

# Create a dedicated non-root system group and user
RUN groupadd --gid 10001 appuser \
    && useradd --uid 10001 --gid appuser --shell /usr/sbin/nologin --create-home appuser

# Copy pre-built virtual environment from the builder stage
COPY --from=builder /opt/venv /opt/venv

# Copy application source and create writable data directory for SQLite
COPY --chown=appuser:appuser app ./app
RUN mkdir -p /app/data && chown -R appuser:appuser /app/data

# Drop root privileges
USER appuser

EXPOSE 8000

# Container-level health check using Python's stdlib (no curl required)
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import os, urllib.request; port = os.getenv('PORT', '8000'); urllib.request.urlopen(f'http://127.0.0.1:{port}/health', timeout=3)" || exit 1

# Use exec so uvicorn runs as PID 1 and handles SIGTERM gracefully
CMD ["sh", "-c", "exec uvicorn app.main:app --host ${HOST:-0.0.0.0} --port ${PORT:-8000} --log-level ${LOG_LEVEL:-info}"]
