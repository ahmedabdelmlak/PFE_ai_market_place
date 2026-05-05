# 🤖 AI Marketplace

A full-stack, Dockerized AI Model Marketplace built with **Next.js 14**, **FastAPI**, **PostgreSQL**, and **Redis** — served via **Nginx**.

## ✨ Features

| Feature | Status |
|---------|--------|
| User Registration & JWT Auth | ✅ |
| AI Model Catalog (browse, search, filter) | ✅ |
| Model Details Page | ✅ |
| Interactive Sandbox (test before buy) | ✅ |
| Purchase & License System | ✅ |
| Developer Portal (upload & sell models) | ✅ |
| Admin Console (approve, reject, user mgmt) | ✅ |
| Beautiful Dark UI (Tailwind + Framer Motion) | ✅ |
| Docker Compose (all services) | ✅ |
| Auto-seeded demo data | ✅ |

---

## 🚀 Quick Start

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)

### 1. Clone & configure
```bash
git clone <your-repo>
cd project
# The .env file is preconfigured for local dev
```

### 2. Launch everything
```bash
docker compose up --build
```

### 3. Open your browser
| Service | URL |
|---------|-----|
| **Frontend** | http://localhost |
| **API Docs** | http://localhost/docs |
| **Redoc** | http://localhost/redoc |

---

## 🔑 Demo Accounts

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@demo.com | Admin@2026 |
| Developer | dev@demo.com | Dev@2026 |
| User | user@demo.com | User@2026 |

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────┐
│                  Nginx :80                   │
│         (reverse proxy + static files)       │
└────────────┬──────────────┬──────────────────┘
             │              │
     /api/* ──►   ◄── /   ──►
             │              │
    ┌─────────▼──┐  ┌───────▼──────┐
    │  FastAPI   │  │   Next.js    │
    │  :8000     │  │   :3000      │
    └─────┬──────┘  └──────────────┘
          │
    ┌─────▼──────────────────────┐
    │  PostgreSQL  │    Redis    │
    │  :5432       │    :6379   │
    └─────────────────────────────┘
```

## 📁 Project Structure

```
project/
├── docker-compose.yml
├── .env
├── nginx/
│   ├── nginx.conf
│   └── conf.d/default.conf
├── backend/                  # FastAPI
│   ├── Dockerfile
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── security.py
│   ├── seed.py
│   ├── models/
│   │   ├── user.py
│   │   ├── ai_model.py
│   │   ├── payment.py
│   │   └── review.py
│   ├── schemas/
│   │   ├── user.py
│   │   ├── ai_model.py
│   │   └── payment.py
│   └── routers/
│       ├── auth.py
│       ├── models.py
│       ├── users.py
│       ├── developer.py
│       ├── admin.py
│       └── payments.py
└── frontend/                 # Next.js 14
    ├── Dockerfile
    ├── src/
    │   ├── app/
    │   │   ├── page.tsx              # Home
    │   │   ├── marketplace/          # Catalog + Detail
    │   │   ├── sandbox/              # Sandbox
    │   │   ├── auth/                 # Login + Register
    │   │   ├── dashboard/            # User Dashboard
    │   │   ├── developer/            # Developer Portal
    │   │   ├── admin/                # Admin Console
    │   │   └── pricing/              # Pricing Page
    │   ├── components/
    │   │   ├── Navbar.tsx
    │   │   ├── Footer.tsx
    │   │   ├── ModelCard.tsx
    │   │   └── ui/Toaster.tsx
    │   ├── lib/
    │   │   ├── api.ts
    │   │   └── utils.ts
    │   ├── store/authStore.ts
    │   └── types/index.ts
    └── tailwind.config.js
```

## 🛠️ Tech Stack

- **Frontend**: Next.js 14, TypeScript, Tailwind CSS, Framer Motion, Zustand, Axios
- **Backend**: FastAPI, SQLAlchemy (async), Pydantic v2, python-jose JWT, Passlib
- **Database**: PostgreSQL 16
- **Cache**: Redis 7
- **Proxy**: Nginx 1.25
- **Containers**: Docker + Docker Compose

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register new user |
| POST | `/auth/login` | Login → JWT token |
| GET | `/models` | List models (search, filter, sort) |
| GET | `/models/featured` | Featured models |
| GET | `/models/{slug}` | Model detail |
| POST | `/models/{id}/sandbox` | Run inference demo |
| POST | `/payments/purchase` | Purchase a model |
| GET | `/payments/my-purchases` | User's licenses |
| POST | `/developer/models` | Upload a new model |
| GET | `/developer/models` | My models |
| GET | `/admin/stats` | Platform statistics |
| PATCH | `/admin/models/{id}/approve` | Approve model |
| PATCH | `/admin/models/{id}/reject` | Reject model |
| GET | `/admin/users` | List all users |

## 🔧 Development

### Rebuild after code changes
```bash
docker compose up --build
```

### View logs
```bash
docker compose logs -f backend
docker compose logs -f frontend
```

### Access backend shell
```bash
docker compose exec backend bash
```

### Re-seed database
```bash
docker compose exec backend python seed.py


### restart 
```bash
docker compose restart backend
```
