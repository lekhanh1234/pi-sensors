# Multi-stage to keep image small and cache deps
FROM python:3.12-slim AS base

# Allow switching to a platform image optimized for Raspberry Pi if building on x86
# Example: docker buildx build --platform linux/arm64 ...

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
       libgpiod3 \
       gcc \
       build-essential \
       curl \
       ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh -s \
    && echo 'export PATH="/root/.local/bin:$PATH"' >> /etc/profile
ENV PATH="/root/.local/bin:${PATH}"

WORKDIR /app

COPY pyproject.toml ./

# Resolve and install project dependencies (creates .venv)
RUN uv sync --no-dev

# Copy source
COPY main.py ./

CMD ["uv", "run", "python", "-u", "main.py"]


