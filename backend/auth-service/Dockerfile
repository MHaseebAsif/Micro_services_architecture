# syntax=docker/dockerfile:1

# =============================================================================
# auth-service — multi-stage production image
# Build context: backend/ (parent of auth-service/)
#   docker build -f auth-service/Dockerfile -t kb/auth-service:latest .
# =============================================================================

ARG SERVICE_PORT=8001

# --- Builder: compile native deps & install Python packages -------------------
FROM python:3.12-slim AS builder

WORKDIR /build

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY auth-service/requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt
RUN pip install --no-cache-dir --prefix=/install cryptography

# --- Runtime: minimal attack surface, non-root user -------------------------
FROM python:3.12-slim AS runtime

ARG SERVICE_PORT
ENV SERVICE_PORT=${SERVICE_PORT}
ENV PORT=${SERVICE_PORT}
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH=/app

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 10001 appgroup \
    && useradd --uid 10001 --gid appgroup --shell /sbin/nologin --create-home appuser

COPY --from=builder /install /usr/local
COPY shared /app/shared
COPY auth-service /app
COPY docker/scripts/service-entrypoint.sh /entrypoint.sh
COPY auth-service/scripts/docker-migrate.sh /docker-migrate.sh

# Use committed dev keys when present; only generate for fresh images (K8s mounts secrets in prod)
RUN sed -i 's/\r$//' /entrypoint.sh /docker-migrate.sh \
    && python -c "\
from pathlib import Path; \
from cryptography.hazmat.primitives import serialization; \
from cryptography.hazmat.primitives.asymmetric import rsa; \
key_dir = Path('configs/keys'); key_dir.mkdir(parents=True, exist_ok=True); \
priv = key_dir / 'private.pem'; pub = key_dir / 'public.pem'; \
if not priv.exists() or not pub.exists(): \
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048); \
    priv.write_bytes(private_key.private_bytes(encoding=serialization.Encoding.PEM, format=serialization.PrivateFormat.PKCS8, encryption_algorithm=serialization.NoEncryption())); \
    pub.write_bytes(private_key.public_key().public_bytes(encoding=serialization.Encoding.PEM, format=serialization.PublicFormat.SubjectPublicKeyInfo))" \
    && chown -R appuser:appgroup /app /entrypoint.sh /docker-migrate.sh \
    && chmod +x /entrypoint.sh /docker-migrate.sh

USER appuser

EXPOSE ${SERVICE_PORT}

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:${SERVICE_PORT}/health')"

ENTRYPOINT ["/entrypoint.sh"]
