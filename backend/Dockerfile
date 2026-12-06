# Base fixada por versão e digest; o Dependabot (ecossistema docker) propõe as
# atualizações (ADR 0012).
FROM python:3.12.16-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

# A imagem oficial do Python é reconstruída com atraso em relação às
# correções de segurança do Debian (a 3.12.16 ainda vinha com o openssl
# 3.5.9). Aplica as atualizações já publicadas no build: o resultado depende
# do dia do build, o que é aceito em troca de não esperar o upstream.
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:0.13.1 /uv /uvx /usr/local/bin/

WORKDIR /app

# UV_NO_CACHE: o cache do uv não vai para a imagem (antes ficava em
# /root/.cache/uv, com uma segunda cópia de cada pacote).
# O venv fica em /opt/venv, fora de /app: no docker compose o código é
# montado em /app e o venv da imagem continua visível sem volume próprio.
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_LINK_MODE=copy \
    UV_NO_CACHE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-install-project

COPY . .
RUN uv sync --locked

# Daqui em diante o venv é só leitura para o processo: `uv run` usa o que já
# está instalado em vez de sincronizar (o que exigiria escrever em /opt/venv).
# Dependência nova = rebuild da imagem.
ENV PATH="/opt/venv/bin:$PATH" \
    UV_NO_SYNC=1

# Usuário sem privilégios. Código e venv continuam do root: o processo lê,
# mas não altera, o que foi instalado na imagem.
RUN groupadd --system --gid 10001 noar \
    && useradd --system --uid 10001 --gid noar --no-create-home --shell /usr/sbin/nologin noar
USER noar

EXPOSE 8000

# Default command for hosted deploys (docker-compose overrides it): apply
# pending migrations, then serve on the port the platform assigns ($PORT on
# Render), falling back to 8000.
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn noar.api.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
