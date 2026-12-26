# syntax=docker/dockerfile:1

FROM python:3.12-slim

ARG DITING_VERSION=v0.19.0

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    DITING_VERSION=${DITING_VERSION} \
    DITING_BIN=/usr/local/bin/diting \
    DITING_NO_PLUGINS=1 \
    ADAPTER_BIND_ADDR=:8090

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    fonts-liberation \
    && VER="${DITING_VERSION#v}" \
    && mkdir -p /tmp/diting \
    && curl -fsSL "https://github.com/yinnho/diting/releases/download/${DITING_VERSION}/diting-${VER}-x86_64-unknown-linux-musl.tar.gz" -o /tmp/diting.tar.gz \
    && tar -xzf /tmp/diting.tar.gz -C /tmp/diting \
    && find /tmp/diting -type f -name diting -exec mv {} /usr/local/bin/diting \; \
    && chmod +x /usr/local/bin/diting \
    && rm -rf /tmp/diting /tmp/diting.tar.gz \
    && apt-get purge -y --auto-remove curl \
    && rm -rf /var/lib/apt/lists/*

COPY diting/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY _shared/__init__.py _shared/py_runtime.py /app/_shared/
COPY diting/app.py /app/app.py

RUN useradd --create-home --shell /bin/sh adapter \
    && chown -R adapter:adapter /app

USER adapter
EXPOSE 8090

ENTRYPOINT ["python3", "/app/app.py"]
