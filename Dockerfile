FROM python:3.12-slim

LABEL org.opencontainers.image.source=https://github.com/ZanderNHoo/bike-etl
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-install-project

COPY . .

ENV PATH="/app/.venv/bin:$PATH"

CMD ["python", "etl.py"]