# KnowledgeBase Frontend

Modern React + Tailwind UI for the AI Knowledge Base SaaS platform. All API calls go through Kong Gateway.

## Stack

- **React 19** + TypeScript + Vite
- **Tailwind CSS v4** — glassmorphism dark theme
- **Framer Motion** — page transitions and micro-interactions
- **TanStack Query** — server state
- **Zustand** — auth persistence
- **Axios** — API client with JWT refresh
- **Sonner** — toast notifications

## Quick start (local dev)

1. Start the backend stack:

```powershell
cd backend\docker
docker compose --env-file .env up -d
```

2. Run the frontend:

```powershell
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** — Vite proxies `/api` → Kong (`localhost:8000`).

## Docker (production build)

Included in `backend/docker/docker-compose.yml`:

```powershell
docker compose --env-file .env up -d frontend
```

Open **http://localhost:3000** — nginx serves the SPA and proxies `/api` to Kong.

## API integration

| Feature | Kong path |
|---------|-----------|
| Auth (signup, login, OTP, refresh, logout, reset) | `/api/auth/*` |
| User profile | `/api/users/*` |
| Tenants & RBAC | `/api/tenants/*` |
| Collections & documents | `/api/document/*` |
| AI embed / retrieve / index | `/api/ai/*` |
| Chat sessions | `/api/chat/*` |
| Notifications | `/api/notifications/*` |

## Auth flow

1. **Sign up** → verify OTP via email
2. **Login** → JWT stored in localStorage (`kb-auth`)
3. Protected routes send `Authorization: Bearer <token>`
4. On 401, client auto-refreshes via `/api/auth/refresh`

## Environment

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_URL` | _(empty)_ | API base URL. Empty = same-origin (proxy). Set `http://localhost:8000` for direct Kong access. |
