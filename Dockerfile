# Imagen de Cibertools (Flask + gunicorn) sobre Python Alpine
FROM python:3.13-alpine

ARG APP_VERSION=local
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION=${APP_VERSION} \
    DATABASE=/data/cibertools.db

WORKDIR /srv/cibertools

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && adduser -D -H -u 10001 cibertools \
    && mkdir /data \
    && chown cibertools /data

COPY app/ app/
COPY wsgi.py .

USER cibertools
EXPOSE 8000
VOLUME ["/data"]

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s \
  CMD wget -qO- http://127.0.0.1:8000/health

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "wsgi:app"]
