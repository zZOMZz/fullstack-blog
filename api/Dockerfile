FROM python:3.15-slim-trixie AS builder

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/uv

COPY pyproject.toml uv.lock ./

RUN uv sync --locked --no-dev

FROM python:3.15-slim-trixie AS runtime
RUN useradd --system --no-create-home app

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY app ./app

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1
USER app
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
