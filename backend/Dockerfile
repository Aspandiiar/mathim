FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim AS api

WORKDIR /app

ENV PYTHONPATH=/app/src UV_LINK_MODE=copy PATH=/app/.venv/bin:$PATH

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev --no-install-project

COPY src/ ./src/
COPY migrations/ ./migrations/
COPY alembic.ini .

RUN useradd --uid 10001 --create-home mathim && \
    install -d -o mathim -g mathim /home/mathim/outputs

USER mathim

CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --no-access-log"]

FROM docker:cli AS dockercli

FROM api AS worker

COPY --from=dockercli /usr/local/bin/docker /usr/local/bin/docker

CMD ["python", "-m", "app.workers.job_worker"]

FROM api AS railway