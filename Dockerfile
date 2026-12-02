FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    OMP_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1 \
    MKL_NUM_THREADS=1 \
    HOME=/tmp

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && pip install --no-cache-dir "gunicorn==22.0.0"

COPY . .

RUN groupadd --gid 10001 appuser \
    && useradd --uid 10001 --gid 10001 --home-dir /home/appuser --create-home --shell /usr/sbin/nologin appuser \
    && mkdir -p /app/intent_entity_platform/data \
    && chown -R 10001:10001 /app /home/appuser

USER 10001:10001

EXPOSE 5000

ENV HOST=0.0.0.0 PORT=5000 SERP_PROVIDER=ddg_fallback

HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/api/health', timeout=4)"

CMD ["gunicorn", "--workers", "2", "--threads", "8", "--timeout", "300", "--bind", "0.0.0.0:5000", "--access-logfile", "-", "--error-logfile", "-", "--max-requests", "1000", "--max-requests-jitter", "100", "wsgi:app"]
