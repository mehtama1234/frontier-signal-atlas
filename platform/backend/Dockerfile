# Keep the backup clients on the same Debian release as the Python runtime so
# the copied PostgreSQL 16 binaries and their shared libraries stay compatible.
FROM postgres:16-trixie AS postgres-client

RUN mkdir -p /pg-client/bin /pg-client/lib \
    && cp /usr/lib/postgresql/16/bin/pg_dump /usr/lib/postgresql/16/bin/pg_restore /pg-client/bin/ \
    && for binary in /pg-client/bin/pg_dump /pg-client/bin/pg_restore; do \
         ldd "$binary"; \
       done \
       | awk '/=> \// {print $3} /^\// {print $1}' \
       | sort -u \
       | xargs -r -n 1 cp -L -t /pg-client/lib/ \
    && test -x /pg-client/bin/pg_dump \
    && test -x /pg-client/bin/pg_restore \
    && test -n "$(find /pg-client/lib -type f -print -quit)"

FROM python:3.12-slim-trixie

COPY --from=postgres-client /pg-client /opt/postgres-client

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/postgres-client/bin:${PATH}" \
    LD_LIBRARY_PATH="/opt/postgres-client/lib"

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends bubblewrap \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml .
COPY alembic.ini .
COPY alembic alembic
COPY app app
RUN chmod -R a+rX /app && pip install --no-cache-dir .
RUN pg_dump --version | grep -q ' 16\.' \
    && pg_restore --version | grep -q ' 16\.'
COPY tests tests
RUN chmod -R a+rX /app/tests

RUN groupadd -r signaldesk && useradd -r -g signaldesk -d /app -s /sbin/nologin signaldesk

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health/live', timeout=3)" || exit 1

USER signaldesk

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
