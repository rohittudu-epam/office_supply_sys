# Office Supply Management System

A full-stack application for managing office supply requests and inventory, built with microservices architecture.

## Architecture Overview

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────────────────────┐
│   Next.js    │────▶│  API Gateway │────▶│  Microservices                  │
│   Frontend   │     │  (FastAPI)   │     │  ┌──────┐ ┌───────┐ ┌────────┐ │
│   :3000      │     │  :8000       │     │  │ Auth │ │Request│ │Inventor│ │
└─────────────┘     └──────────────┘     │  │:8001 │ │:8002  │ │:8003   │ │
                                          │  └──────┘ └───────┘ └────────┘ │
                                          │  ┌────────┐                     │
                                          │  │History │                     │
                                          │  │:8004   │                     │
                                          │  └────────┘                     │
                                          └─────────────────────────────────┘
                                                    │         │
                                          ┌─────────┘         └──────────┐
                                          ▼                              ▼
                                   ┌────────────┐               ┌────────────┐
                                   │ PostgreSQL │               │  RabbitMQ  │
                                   │   :5432    │               │   :5672    │
                                   └────────────┘               └────────────┘
```

## Tech Stack

| Layer      | Technology                     |
|------------|--------------------------------|
| Frontend   | Next.js (App Router), Tailwind CSS, Zustand |
| Backend    | Python, FastAPI                |
| Database   | PostgreSQL                     |
| Messaging  | RabbitMQ                       |
| Auth       | JWT (access + refresh tokens), bcrypt |
| Infra      | Docker, Docker Compose         |

## Project Structure

```
office_supply_system/
├── docker-compose.yml
├── .env.example
├── client/                        # Next.js frontend
│   ├── app/
│   │   ├── login/page.tsx
│   │   ├── register/page.tsx
│   │   ├── dashboard/page.tsx
│   │   ├── requests/new/page.tsx
│   │   ├── history/page.tsx
│   │   └── inventory/page.tsx
│   ├── components/
│   │   ├── Navbar.tsx
│   │   └── AuthGuard.tsx
│   └── lib/
│       ├── api.ts
│       └── store.ts
├── server/
│   ├── shared/                    # Shared utilities
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── events.py
│   │   └── auth.py
│   ├── api_gateway/               # API Gateway
│   │   └── main.py
│   ├── services/
│   │   ├── auth/                  # Auth Service
│   │   │   ├── main.py
│   │   │   ├── routes.py
│   │   │   ├── schemas.py
│   │   │   ├── service.py
│   │   │   ├── models.py
│   │   │   └── database.py
│   │   ├── request/               # Request Service
│   │   │   ├── main.py
│   │   │   ├── routes.py
│   │   │   ├── schemas.py
│   │   │   ├── service.py
│   │   │   ├── models.py
│   │   │   └── database.py
│   │   ├── inventory/             # Inventory Service
│   │   │   ├── main.py
│   │   │   ├── routes.py
│   │   │   ├── schemas.py
│   │   │   ├── service.py
│   │   │   ├── models.py
│   │   │   ├── database.py
│   │   │   └── consumer.py
│   │   └── history/               # History Service
│   │       ├── main.py
│   │       ├── routes.py
│   │       ├── schemas.py
│   │       ├── service.py
│   │       ├── models.py
│   │       ├── database.py
│   │       └── consumer.py
│   ├── seed.py
│   ├── init-db.sql
│   └── requirements.txt
```

## Quick Start (Docker)

### Prerequisites
- Docker & Docker Compose installed

### Run everything with one command:

```bash
docker compose up --build
```

This starts:
- **PostgreSQL** on port 5432 (with 4 databases auto-created)
- **RabbitMQ** on port 5672 (management UI at http://localhost:15672)
- **Auth Service** on port 8001
- **Request Service** on port 8002
- **Inventory Service** on port 8003
- **History Service** on port 8004
- **API Gateway** on port 8000
- **Frontend** on http://localhost:3000

### Seed sample data:

```bash
# After all services are up (wait ~15 seconds)
cd server
pip install httpx
python seed.py
```

## Default Credentials (from seed)

| Role     | Username | Password  |
|----------|----------|-----------|
| Admin    | admin    | admin123  |
| Employee | john     | john1234  |

## API Endpoints

All requests go through the API Gateway at `http://localhost:8000/api`.

### Auth
| Method | Endpoint              | Description           |
|--------|-----------------------|-----------------------|
| POST   | /api/auth/register    | Register a new user   |
| POST   | /api/auth/login       | Login                 |
| POST   | /api/auth/refresh     | Refresh access token  |

### Requests
| Method | Endpoint                   | Auth     | Description               |
|--------|----------------------------|----------|---------------------------|
| POST   | /api/requests/             | Employee | Create supply request     |
| GET    | /api/requests/my           | Employee | Get own requests          |
| GET    | /api/requests/             | Admin    | Get all requests          |
| PATCH  | /api/requests/{id}         | Admin    | Approve/reject request    |

### Inventory
| Method | Endpoint                          | Auth  | Description            |
|--------|-----------------------------------|-------|------------------------|
| GET    | /api/inventory/                   | Admin | List all items         |
| POST   | /api/inventory/                   | Admin | Add inventory item     |
| PATCH  | /api/inventory/{item_name}        | Admin | Update stock           |
| GET    | /api/inventory/check/{name}/{qty} | Admin | Check stock availability |

### History
| Method | Endpoint            | Auth     | Description          |
|--------|---------------------|----------|----------------------|
| GET    | /api/history/my     | Any user | Own request history  |
| GET    | /api/history/       | Admin    | All history entries  |

## Event-Driven Flow (RabbitMQ)

```
Request Created  ──▶  history_queue (History Service records it)
Request Approved ──▶  inventory_queue (Inventory Service deducts stock)
                 ──▶  history_queue (History Service records it)
Request Rejected ──▶  history_queue (History Service records it)
Inventory Updated ──▶ history_queue (History Service records it)
```

## Database Schema

### Auth DB - `users`
| Column          | Type         | Constraints          |
|-----------------|--------------|----------------------|
| id              | UUID         | PK                   |
| username        | VARCHAR(50)  | UNIQUE, NOT NULL     |
| email           | VARCHAR(255) | UNIQUE, NOT NULL     |
| hashed_password | VARCHAR(255) | NOT NULL             |
| role            | ENUM         | employee/admin       |
| created_at      | TIMESTAMPTZ  | DEFAULT now()        |

### Request DB - `supply_requests`
| Column           | Type         | Constraints          |
|------------------|--------------|----------------------|
| id               | UUID         | PK                   |
| employee_id      | UUID         | NOT NULL, INDEXED    |
| item_name        | VARCHAR(200) | NOT NULL             |
| quantity         | INTEGER      | NOT NULL             |
| remarks          | TEXT         | NULLABLE             |
| status           | ENUM         | pending/approved/rejected |
| rejection_reason | TEXT         | NULLABLE             |
| reviewed_by      | UUID         | NULLABLE             |
| created_at       | TIMESTAMPTZ  | DEFAULT now()        |
| updated_at       | TIMESTAMPTZ  | DEFAULT now()        |

### Inventory DB - `inventory_items`
| Column     | Type         | Constraints          |
|------------|--------------|----------------------|
| id         | UUID         | PK                   |
| item_name  | VARCHAR(200) | UNIQUE, NOT NULL     |
| quantity   | INTEGER      | NOT NULL, DEFAULT 0  |
| created_at | TIMESTAMPTZ  | DEFAULT now()        |
| updated_at | TIMESTAMPTZ  | DEFAULT now()        |

### History DB - `history_entries`
| Column           | Type         | Constraints          |
|------------------|--------------|----------------------|
| id               | UUID         | PK                   |
| request_id       | VARCHAR(50)  | NOT NULL, INDEXED    |
| employee_id      | VARCHAR(50)  | NOT NULL, INDEXED    |
| item_name        | VARCHAR(200) | NOT NULL             |
| quantity         | INTEGER      | NOT NULL             |
| remarks          | TEXT         | NULLABLE             |
| status           | VARCHAR(20)  | NOT NULL             |
| event_type       | VARCHAR(50)  | NOT NULL             |
| rejection_reason | TEXT         | NULLABLE             |
| reviewed_by      | VARCHAR(50)  | NULLABLE             |
| event_timestamp  | TIMESTAMPTZ  | DEFAULT now()        |

## Local Development (without Docker)

### Backend
```bash
cd server
pip install -r requirements.txt

# Start PostgreSQL and RabbitMQ locally, then create databases:
psql -U postgres -f init-db.sql

# Start each service in a separate terminal:
uvicorn services.auth.main:app --port 8001 --reload
uvicorn services.request.main:app --port 8002 --reload
uvicorn services.inventory.main:app --port 8003 --reload
uvicorn services.history.main:app --port 8004 --reload
uvicorn api_gateway.main:app --port 8000 --reload
```

### Frontend
```bash
cd client
npm install
cp .env.example .env.local
npm run dev
```

## Security Notes

- Passwords hashed with bcrypt
- JWT access tokens (30 min) + refresh tokens (7 days)
- Role-based access control on every endpoint
- Input validation via Pydantic schemas
- SQL injection prevention via SQLAlchemy ORM
- CORS restricted to frontend origin
