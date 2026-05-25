# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Quick Start

### Full stack (recommended)
```bash
docker compose up --build
# Seed sample data after ~15s:
cd server && pip install httpx && python seed.py
```

### Local development (without Docker)
```bash
# Backend — run each in a separate terminal from server/
cd server
pip install -r requirements.txt
psql -U postgres -f init-db.sql
uvicorn services.auth.main:app --port 8001 --reload
uvicorn services.request.main:app --port 8002 --reload
uvicorn services.inventory.main:app --port 8003 --reload
uvicorn services.history.main:app --port 8004 --reload
uvicorn api_gateway.main:app --port 8000 --reload

# Frontend
cd client
npm install
cp .env.example .env.local
npm run dev
```

### Frontend commands (from `client/`)
```bash
npm run dev      # dev server
npm run build    # production build
npm run lint     # ESLint
```

### No tests exist
There is no test infrastructure (no pytest, jest, or vitest config) anywhere in the project.

## Architecture

**Next.js 16 frontend → API Gateway (FastAPI :8000) → 4 Python microservices → PostgreSQL + RabbitMQ**

The API gateway (`server/api_gateway/main.py`) is a pure reverse proxy: it prefix-matches `/api/{service}` against a `ROUTE_MAP` and forwards the request verbatim via `httpx`. It does **not** validate JWTs — each service does its own auth.

### Services and ports
| Service | Port | Database |
|---------|------|----------|
| API Gateway | 8000 | — |
| Auth | 8001 | auth_db |
| Request | 8002 | request_db |
| Inventory | 8003 | inventory_db |
| History | 8004 | history_db |

### Shared server code (`server/shared/`)
All services import from here:
- `config.py` — reads all env vars (JWT_SECRET, DB URLs, RABBITMQ_URL, etc.)
- `database.py` — `get_engine()` / `get_session_factory()` factory functions (asyncpg, pool_size=5)
- `auth.py` — `create_access_token`, `create_refresh_token`, `decode_token` (PyJWT, HS256)
- `events.py` — `publish_event(routing_key, payload)` and `consume_events(queue_name, routing_keys, handler)` via aio_pika; exchange name `"office_supply_events"` (TOPIC, durable)

Each service has the same file layout: `main.py`, `routes.py`, `schemas.py`, `service.py`, `models.py`, `database.py`. Inventory and history also have `consumer.py` started on FastAPI lifespan.

### Event flow (RabbitMQ)
```
request.created   → history_queue
request.approved  → inventory_queue + history_queue
request.rejected  → history_queue
inventory.updated → history_queue
```
Idempotency in both consumers is **in-memory only** (`_processed_ids` set) — lost on restart.

### Frontend (`client/`)
- **Next.js 16 App Router** — `client/AGENTS.md` warns this version has breaking changes; read `node_modules/next/dist/docs/` before modifying Next.js-specific patterns.
- `lib/store.ts` — Zustand store (`useAuthStore`) with `user`, `accessToken`, `refreshToken`; persists to `localStorage` via `setAuth()` / `logout()` / `hydrate()`.
- `lib/api.ts` — single `request<T>()` wrapper that attaches `Authorization: Bearer` from `localStorage`. All typed API functions live here.
- `components/AuthGuard.tsx` — wraps all protected pages; calls `hydrate()` on mount, redirects to `/login` if unauthenticated, renders `<Navbar>`.

### Roles
`employee` and `admin`. Role is set at registration from the request body with no server-side restriction. Admin endpoints: all of inventory, `GET /requests/`, `PATCH /requests/{id}`.

## Environment variables

Copy from `server/.env.example` for a full list. Key vars:
- `JWT_SECRET` — shared across all services
- `DATABASE_URL_AUTH/REQUEST/INVENTORY/HISTORY` — each service gets its own DB
- `RABBITMQ_URL`, `CORS_ORIGINS`
- `AUTH/REQUEST/INVENTORY/HISTORY_SERVICE_URL` — used by the gateway

Frontend only needs `NEXT_PUBLIC_API_URL` (defaults to `http://localhost:8000/api`).
