# DebateAI

**DebateAI** is an asynchronous, multi-turn platform where users challenge an AI opponent in formal debate structures. Every match is evaluated by an independent, agentic "Judge" pipeline that scores performance across structured criteria, flags logical fallacies, and determines a winner based on dynamic evaluation matrices.

> ⚠️ **This project is not hosted anywhere** — you must run it locally with Docker. See [docs/tech-stack.md](docs/tech-stack.md) for the full technical breakdown.

---

## Prerequisites

Before you begin, make sure you have:

| Tool | Version | Notes |
|------|---------|-------|
| **Docker** | 24+ | Includes Docker Compose v2 (Docker Desktop on Mac/Windows) |
| **Git** | 2.30+ | For cloning the repository |
| **Anthropic API Key** | — | Get one at [console.anthropic.com](https://console.anthropic.com) |

> **WSL2 Users (Windows):** Run Docker Desktop with "Use WSL 2 based engine" enabled. Clone the repo inside your Linux filesystem (e.g., `~/projects/`), not `/mnt/c/...`, for better file-watching performance.

---

## Quick Start (TL;DR)

```bash
# 1. Clone
git clone https://github.com/raymansarowa976/debate-ai.git
cd debate-ai

# 2. Configure environment
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# 3. Edit backend/.env — REQUIRED: set ANTHROPIC_API_KEY
#    Also replace "change-me" secrets with random strings

# 4. Build & start
docker compose up --build

# 5. Run migrations (new terminal)
docker compose exec web python manage.py migrate

# 6. (Optional) Create admin user
docker compose exec web python manage.py createsuperuser

# 7. Open http://localhost
```

---

## Detailed Setup Guide

### 1. Clone the Repository

```bash
git clone https://github.com/raymansarowa976/debate-ai.git
cd debate-ai
```

### 2. Create Environment Files

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

### 3. Configure Backend Environment (`backend/.env`)

Open `backend/.env` in your editor. **The following are required:**

| Variable | Description | Example |
|----------|-------------|---------|
| `ANTHROPIC_API_KEY` | **Required** — Your Anthropic API key | `sk-ant-...` |
| `DJANGO_SECRET_KEY` | Random secret for Django (any long random string) | `openssl rand -base64 48` |
| `JWT_SECRET_KEY` | Random secret for JWT tokens | `openssl rand -base64 48` |
| `POSTGRES_PASSWORD` | Database password | `your-secure-password` |

**Generate secrets quickly:**
```bash
# Run these in your terminal, then copy the output into .env
openssl rand -base64 48  # for DJANGO_SECRET_KEY
openssl rand -base64 48  # for JWT_SECRET_KEY
```

> **Note:** The defaults for `DATABASE_URL`, `REDIS_URL`, `CELERY_BROKER_URL`, `DJANGO_ALLOWED_HOSTS`, and `FRONTEND_URL` are already configured for Docker Compose and typically don't need changes.

### 4. Build and Start All Services

```bash
docker compose up --build
```

This starts **7 services**:
- **PostgreSQL** (port 5432) — primary database
- **Redis** (port 6379) — cache + Celery broker
- **Django Web** (port 8000) — REST API via Gunicorn
- **Django ASGI** (port 8001) — WebSocket/SSE via Uvicorn
- **Celery Worker** — background AI grading tasks
- **Next.js Frontend** (port 3000) — dev server with hot reload
- **Nginx** (port 80) — reverse proxy (single entry point)

> First build takes 3–5 minutes. Subsequent starts are much faster.

### 5. Run Database Migrations

In a **separate terminal** (keep the first one running):

```bash
docker compose exec web python manage.py migrate
```

> Run this on first setup, and again after pulling changes that include new migrations.

### 6. Create an Admin User (Optional)

```bash
docker compose exec web python manage.py createsuperuser
```

Access Django Admin at: **http://localhost/admin/**

### 7. Open the Application

Visit **http://localhost** in your browser.

- Frontend (Next.js) is served at `/`
- API endpoints at `/api/`
- WebSocket connections at `/api/ws/`
- Django Admin at `/admin/`

---

## Common Commands

| Task | Command |
|------|---------|
| Stop (keep data) | `docker compose down` |
| Restart (no rebuild) | `docker compose up` |
| Stop + wipe DB/Redis | `docker compose down -v` |
| View logs | `docker compose logs -f [service]` |
| Rebuild one service | `docker compose up --build [service]` |
| Django shell | `docker compose exec web python manage.py shell` |
| Run tests | `docker compose exec web pytest` |

---

## Project Structure

```
debate-ai/
├── backend/                 # Django project
│   ├── apps/
│   │   ├── accounts/        # Auth, JWT, tokens
│   │   ├── matches/         # Debate matches, WebSocket consumers, AI grading tasks
│   │   ├── evaluations/     # Judge pipeline, scorecards, fallacy detection
│   │   └── core/            # Shared utilities
│   ├── config/              # Django settings, URLs, ASGI/WSGI
│   └── Dockerfile
├── frontend/                # Next.js (App Router)
│   ├── src/
│   │   ├── app/             # Pages & layouts
│   │   ├── components/      # React components (shadcn/ui)
│   │   └── lib/             # Utilities, API clients
│   └── Dockerfile
├── nginx/
│   └── conf.d/default.conf  # Reverse proxy config
├── docker-compose.yml       # Local development stack
├── docker-compose.prod.yml  # Production (uses GHCR images)
└── docs/
    └── tech-stack.md        # Full architecture docs
```

---

## Troubleshooting

### Port 80 Already in Use
```bash
# Find what's using it
sudo lsof -i :80
# Or change nginx port in docker-compose.yml: "8080:80"
```

### "Connection Refused" / Services Not Starting
```bash
# Check service health
docker compose ps
docker compose logs db       # PostgreSQL
docker compose logs redis    # Redis
docker compose logs web      # Django
```

### Migrations Fail
```bash
# Reset database completely
docker compose down -v
docker compose up --build
# Then run migrations again
```

### Frontend Changes Not Reflecting
- Frontend hot-reloads automatically (bind-mounted)
- Backend changes: `docker compose restart web asgi celery_worker`

### Anthropic API Errors
- Verify `ANTHROPIC_API_KEY` in `backend/.env` is correct
- Check you have credits at [console.anthropic.com](https://console.anthropic.com)
- Model defaults to `claude-haiku-4-5` — ensure your key has access

### WSL2 File Watching Issues
If hot-reload doesn't work in WSL2:
```bash
# Clone inside Linux filesystem instead
cd ~
git clone https://github.com/raymansarowa976/debate-ai.git
```

---

## Development Notes

- **Code is bind-mounted** — edits to `backend/` and `frontend/` reflect instantly (frontend hot-reloads; Django/Celery need restart)
- **Nginx is the single entry point** — don't call ports 3000, 8000, or 8001 directly
- **All data persists** in Docker volumes (`pg_data`, `redis_data`) unless you run `down -v`
- **Production deploy** uses `docker-compose.prod.yml` which pulls pre-built GHCR images

---

## License

MIT — see [LICENSE](LICENSE).
