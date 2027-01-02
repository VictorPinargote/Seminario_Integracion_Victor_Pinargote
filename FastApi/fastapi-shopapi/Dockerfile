FROM python:3.12-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev
# El entorno ya quedó instalado: `uv run` no debe volver a sincronizarlo al arrancar.
ENV UV_NO_SYNC=1
# Sin búfer, para ver los logs y los correos de consola al momento.
ENV PYTHONUNBUFFERED=1

COPY app/ ./app/
COPY alembic/ ./alembic/
COPY alembic.ini ./

EXPOSE 8000

CMD ["uv", "run", "gunicorn", "app.main:app", \
     "-k", "uvicorn.workers.UvicornWorker", \
     "--workers", "4", "--bind", "0.0.0.0:8000"]
