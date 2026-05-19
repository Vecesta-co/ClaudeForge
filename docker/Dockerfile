# Constructed and Owned by Vecêstá.co | ClauseForge | Apache 2.0

# Stage 1: Builder
FROM python:3.11-slim as builder

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml .
COPY README.md .
COPY clauseforge/ ./clauseforge/
RUN pip install --no-cache-dir --prefix=/install .

# Stage 2: Runtime
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for ingestion
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    libmupdf-dev \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /install /usr/local
COPY clauseforge/ ./clauseforge/

# Create non-root user
RUN useradd -m clauseforge && \
    chown -R clauseforge:clauseforge /app
USER clauseforge

ENV PYTHONPATH=/app
ENV LOG_LEVEL=INFO
ENV LLM_PROVIDER=ollama
ENV OLLAMA_BASE_URL=http://ollama:11434

EXPOSE 8000

CMD ["python", "-m", "clauseforge.api.main"]
