FROM caddy:2.10-alpine AS caddy

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    NOEMA_JOBS_DB=/var/lib/noema/noema-jobs.sqlite3 \
    NOEMA_INTAKE_DIR=/var/lib/noema/intake \
    NOEMA_MAX_UPLOAD_BYTES=52428800

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates gosu bash \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system noema \
    && useradd --system --gid noema --home-dir /nonexistent --shell /usr/sbin/nologin noema

COPY --from=caddy /usr/bin/caddy /usr/bin/caddy
WORKDIR /app
COPY noema_core/ /app/noema_core/
COPY deploy/render/Caddyfile /etc/caddy/Caddyfile
COPY deploy/render/entrypoint.sh /usr/local/bin/noema-entrypoint

RUN chmod 0755 /usr/local/bin/noema-entrypoint \
    && mkdir -p /var/lib/noema /var/lib/noema/intake /var/lib/noema/caddy \
    && chown -R noema:noema /var/lib/noema

EXPOSE 10000
ENTRYPOINT ["/usr/local/bin/noema-entrypoint"]
