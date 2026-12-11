# Imagen propia de Cibertools sobre Debian (trixie) en dos etapas

# --- Etapa 1: instalar las dependencias aparte -------------------------------
FROM python:3.13-slim-trixie AS dependencias
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# --- Etapa 2: imagen final, solo con lo necesario para ejecutar --------------
FROM python:3.13-slim-trixie

ARG APP_VERSION=local
LABEL org.opencontainers.image.title="cibertools" \
      org.opencontainers.image.authors="Guillermo Gallego López" \
      org.opencontainers.image.source="https://github.com/guillermoogallego13/app-casasir"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION=${APP_VERSION} \
    DATABASE=/data/cibertools.db

COPY --from=dependencias /install /usr/local

RUN useradd --system --uid 10001 --no-create-home --shell /usr/sbin/nologin cibertools \
    && mkdir /data \
    && chown cibertools:cibertools /data

WORKDIR /srv/cibertools
COPY --chown=root:root app/ app/
COPY --chown=root:root wsgi.py .

USER cibertools
EXPOSE 8000
VOLUME ["/data"]

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "wsgi:app"]
