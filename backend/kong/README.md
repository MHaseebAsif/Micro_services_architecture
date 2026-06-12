# Kong Gateway Setup

## Overview

Kong runs in **DB-less declarative mode**. All configuration lives in `kong/kong.yml` and is mounted into the container at `/kong/kong.yml`.

## External API paths

| Client path | Upstream service | Example |
|-------------|------------------|---------|
| `/api/auth/*` | auth-service | `POST /api/auth/login` |
| `/api/users/*` | user-service | `GET /api/users/me` |
| `/api/chat/*` | chat-service | `POST /api/chat` |
| `/api/document/*` | document-service | `GET /api/document/documents` |
| `/api/ai/*` | ai-service | `POST /api/ai/retrieve` |

`strip_path: true` removes the gateway prefix and forwards to the service's `/api/v1` base URL.

## Plugins

| Plugin | Scope | Purpose |
|--------|-------|---------|
| **cors** | All routes | Cross-origin access |
| **jwt** | Protected routes | RS256 validation via auth-service public key |
| **rate-limiting** | All routes | Abuse protection (local; use Redis in prod) |
| **file-log** | All routes | Request logging to stdout |
| **correlation-id** | Global | `X-Request-Id` tracing |
| **post-function** | Protected | Parses Bearer JWT payload and injects `X-User-Id`, `X-Tenant-Id`, `X-Roles` (runs after JWT plugin) |

## Docker setup

```powershell
cd backend\docker
docker compose up -d kong
```

Kong proxy: `http://localhost:8000`  
Kong admin: `http://localhost:8444`

## Validate config

```powershell
docker run --rm -v "${PWD}/../kong/kong.yml:/kong/kong.yml" kong:3.6 kong config parse /kong/kong.yml
```

## Update JWT public key

1. Copy `auth-service/configs/keys/public.pem`
2. Update `consumers[0].jwt_secrets[0].rsa_public_key` in `kong/kong.yml`
3. Restart Kong: `docker compose restart kong`

## Kubernetes

1. Apply base manifests (includes Kong + Konga stubs):
   ```powershell
   kubectl apply -k backend/k8s/base
   ```

2. Load the **full** declarative config from Git (required — the checked-in ConfigMap is a placeholder):
   ```powershell
   kubectl create configmap kong-declarative-config `
     --from-file=kong.yml=backend/kong/kong.yml `
     -n knowledgebase --dry-run=client -o yaml | kubectl apply -f -
   kubectl rollout restart deployment/kong -n knowledgebase
   ```

3. Kong proxy is exposed via `LoadBalancer` service `kong:80` → container `8000`.  
   Kong Admin API: `kong:8444` (restrict to cluster-internal; Konga uses this).

See `k8s/infra/kong/deployment.yaml` and `k8s/infra/konga/deployment.yaml`.

## Production notes

- Switch `rate-limiting` policy from `local` to `redis`
- Terminate TLS at Kong or an external load balancer
- Restrict Kong Admin API (`8444`) to internal network only
- Use Konga or decK for GitOps sync in larger teams
