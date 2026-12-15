# Codex CLI y la aplicación se instalan dentro de la imagen, no en el host.
FROM python:3.13-slim

ARG CODEX_VERSION=0.177.4

ENV APP_ENV=production \
    CODEX_HOME=/var/lib/codex \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
    && apt-get install --no-install-recommends --yes nodejs npm \
    && npm install --global "@openai/codex@${CODEX_VERSION}" \
    && rm -rf /var/lib/apt/lists/* /root/.npm

COPY pyproject.toml README.md ./
COPY src/ ./src/

RUN python -m pip install --no-cache-dir . \
    && useradd --system --create-home --uid 10001 app \
    && mkdir -p "${CODEX_HOME}" \
    && chown app:app "${CODEX_HOME}"

USER app

CMD ["python", "-m", "app.entrypoint"]
