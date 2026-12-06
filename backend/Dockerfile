# Base fixada por versão e digest; o Dependabot (ecossistema docker) propõe as
# atualizações, que trazem os pacotes do Debian corrigidos (ADR 0012).
FROM python:3.12.16-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

COPY --from=ghcr.io/astral-sh/uv:0.13.1 /uv /uvx /usr/local/bin/

WORKDIR /app

# UV_NO_CACHE: o cache do uv não vai para a imagem (antes ficava em
# /root/.cache/uv, com uma segunda cópia de cada pacote).
ENV UV_PROJECT_ENVIRONMENT=/app/.venv \
    UV_LINK_MODE=copy \
    UV_NO_CACHE=1 \
    PYTHONUNBUFFERED=1

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-install-project

COPY . .
RUN uv sync --locked

ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000

# Default command for hosted deploys (docker-compose overrides it): apply
# pending migrations, then serve on the port the platform assigns ($PORT on
# Render), falling back to 8000.
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn noar.api.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
