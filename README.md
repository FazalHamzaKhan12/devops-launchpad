# Task Manager API

A production-style, Dockerized **Task Manager REST API** built with Python and FastAPI. Designed as a clean, beginner-friendly project for practising automated deployments to AWS EC2 using Docker Compose and GitHub Container Registry (GHCR).

## Features

- **FastAPI REST API** with full CRUD operations for tasks and query filtering (`completed`, `priority`).
- **Health Check Endpoint** (`GET /health`) that verifies both service availability and SQLite connectivity.
- **SQLite Persistence** stored in a Docker named volume so data survives container restarts and server reboots.
- **Environment Configuration** managed via `.env` and Pydantic Settings (`.env.example` included with placeholders only).
- **Unit Tests** with `pytest` and isolated temporary databases per test.
- **Code Quality** configured with `ruff` for linting and formatting.
- **Production Multi-Stage Dockerfile** using `python:3.12-slim` and a non-root user (`appuser`).
- **Docker Compose** with health checks, automatic restart policy (`unless-stopped`), and GHCR image support.

---

## Project Structure

```text
.
├── app/
│   ├── __init__.py
│   ├── config.py          # Environment-based settings (Pydantic Settings)
│   ├── database.py        # SQLite repository layer
│   ├── main.py            # FastAPI app factory & entry point
│   ├── schemas.py         # Request/response Pydantic models
│   └── routers/
│       ├── __init__.py
│       ├── health.py      # GET /health
│       └── tasks.py       # /api/v1/tasks CRUD endpoints
├── tests/
│   ├── __init__.py
│   ├── conftest.py        # TestClient & isolated temp DB fixture
│   ├── test_health.py     # Root & health endpoint tests
│   └── test_tasks.py      # Task CRUD & validation tests
├── .dockerignore
├── .env.example           # Placeholder environment template (commit this)
├── .gitignore
├── Dockerfile             # Multi-stage build with non-root user
├── docker-compose.yml     # Local & EC2 deployment configuration
├── pyproject.toml         # Project metadata, Ruff & pytest configuration
├── requirements.txt       # Production dependencies
├── requirements-dev.txt   # Local dev, test, and linting dependencies
└── README.md
```

---

## API Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/` | API metadata and links to docs/health |
| `GET` | `/health` | Health check (returns `200 OK` when app & DB are healthy) |
| `GET` | `/docs` | Interactive Swagger UI |
| `POST` | `/api/v1/tasks` | Create a new task |
| `GET` | `/api/v1/tasks` | List tasks (optional filters: `?completed=true&priority=high`) |
| `GET` | `/api/v1/tasks/{task_id}` | Get a single task by ID |
| `PATCH` | `/api/v1/tasks/{task_id}` | Partially update a task |
| `DELETE` | `/api/v1/tasks/{task_id}` | Delete a task |

Quick `curl` test:

```bash
# Check health
curl http://localhost:8000/health

# Create a task
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Deploy to EC2", "priority": "high"}'

# List all tasks
curl http://localhost:8000/api/v1/tasks
```

---

## Running Locally (Before Deployment)

### 1. Prepare Environment Variables

Copy the template file to `.env`:

```bash
cp .env.example .env
```

For local runs **without** Docker, update `DATABASE_PATH` in `.env` to `./data/tasks.db` (or pass it as an environment variable). For Docker runs, keep `DATABASE_PATH=/app/data/tasks.db` and set `IMAGE_NAME=task-manager-api:local`.

### 2. Run with Python Directly (Development & Testing)

Create a virtual environment and install development dependencies:

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

Run tests and linting:

```bash
# Run unit tests
pytest

# Run Ruff linter and format check
ruff check .
ruff format --check .
```

Start the API locally:

```bash
# Linux / macOS
DATABASE_PATH=./data/tasks.db uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

```powershell
# Windows (PowerShell)
$env:DATABASE_PATH="./data/tasks.db"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000/docs` in your browser to explore the API.

### 3. Run Locally with Docker Compose

Make sure `.env` exists (with `IMAGE_NAME=task-manager-api:local` and `DATABASE_PATH=/app/data/tasks.db`), then build and start the container:

```bash
docker compose up --build -d
```

Verify the container is healthy and running as a non-root user:

```bash
# Check container status and health (wait ~10-30s for "healthy")
docker compose ps

# Confirm the process runs as non-root user "appuser"
docker exec task-manager-api whoami

# Test the health endpoint
curl http://localhost:8000/health
```

Stop and remove the container when finished (add `-v` to also wipe the SQLite volume):

```bash
docker compose down
```

---

## Preparing an Ubuntu EC2 Instance

### 1. Install Docker and Docker Compose on Ubuntu EC2

SSH into your Ubuntu EC2 instance (Ubuntu 22.04 LTS or 24.04 LTS) and install Docker Engine and the Docker Compose v2 plugin from Docker's official repository:

```bash
# 1. Update apt and install prerequisite packages
sudo apt-get update
sudo apt-get install -y ca-certificates curl

# 2. Add Docker's official GPG key
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

# 3. Add the Docker apt repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 4. Install Docker Engine, CLI, containerd, and Compose plugin
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Allow your `ubuntu` user to run Docker without `sudo`:

```bash
sudo usermod -aG docker "$USER"
```

Log out and SSH back in (or run `newgrp docker`) for the group membership to take effect, then verify:

```bash
docker --version
docker compose version
```

### 2. Configure the Server to Pull and Run from GitHub Container Registry (GHCR)

If your GHCR package is **private**, authenticate Docker on the EC2 server using a GitHub Personal Access Token (classic) with **only** the `read:packages` scope (least privilege):

1. On GitHub, go to **Settings → Developer settings → Personal access tokens → Tokens (classic)** and generate a token with `read:packages`.
2. On the EC2 instance, log in without saving your token to shell history:

```bash
read -rsp "Enter GitHub PAT (read:packages): " GHCR_TOKEN
echo ""
echo "$GHCR_TOKEN" | docker login ghcr.io -u <your-github-username> --password-stdin
unset GHCR_TOKEN
```

> **Note:** If your GHCR package is **public**, `docker login` is not required to pull images.

Next, create a deployment directory on the EC2 server and place `docker-compose.yml` and `.env` inside it:

```bash
sudo mkdir -p /opt/task-manager-api
sudo chown -R "$USER":"$USER" /opt/task-manager-api
cd /opt/task-manager-api
```

Copy `docker-compose.yml` and `.env.example` (as `.env`) onto the server (via `scp` or by cloning your repo), then edit `.env` for production:

```dotenv
APP_NAME="Task Manager API"
APP_ENV=production
APP_VERSION=1.0.0
HOST=0.0.0.0
PORT=8000
HOST_PORT=8000
LOG_LEVEL=info
DATABASE_PATH=/app/data/tasks.db
IMAGE_NAME=ghcr.io/<your-github-username>/<your-repo-name>:latest
```

Pull the image from GHCR and start the container in detached mode (`--no-build` guarantees Docker uses the pulled registry image rather than trying to build locally):

```bash
docker compose pull
docker compose up -d --no-build
```

Verify the deployment:

```bash
docker compose ps
curl http://localhost:8000/health
```

### 3. Configure Automatic Restart After Server Reboot

Two settings work together to guarantee your API starts automatically after an EC2 reboot:

1. **Enable Docker services on boot** (systemd):

   ```bash
   sudo systemctl enable docker.service
   sudo systemctl enable containerd.service
   ```

   Verify they are enabled:

   ```bash
   systemctl is-enabled docker.service containerd.service
   ```

2. **Container restart policy** (already configured in `docker-compose.yml`):

   ```yaml
   restart: unless-stopped
   ```

   Because `restart: unless-stopped` is set, Docker automatically restarts the `task-manager-api` container whenever the Docker daemon starts after a reboot (unless you manually stopped it with `docker compose stop` or `docker compose down`).

**Test reboot persistence:**

```bash
sudo reboot
```

Wait ~60 seconds, SSH back into the instance, and confirm the container is running and healthy without manual intervention:

```bash
docker ps
curl http://localhost:8000/health
```

---

## Deployment Checklist (EC2)

- **Security Group**: Allow inbound TCP port `22` (SSH, restricted to your IP) and inbound TCP port `8000` (or `80`/`443` if you place Nginx/Caddy in front of the API).
- **Updating to a new image release** (what your future deployment automation will trigger):

  ```bash
  cd /opt/task-manager-api
  docker compose pull
  docker compose up -d --no-build --remove-orphans
  docker image prune -f
  ```

- **External verification**:

  ```bash
  curl http://<EC2_PUBLIC_IP>:8000/health
  ```

---

## Troubleshooting

### Container shows `unhealthy` in `docker compose ps`

Inspect the health check logs and application logs:

```bash
docker inspect --format '{{json .State.Health}}' task-manager-api | python3 -m json.tool
docker compose logs --tail 50 api
```

Common causes:
- `PORT` in `.env` does not match what the app is listening on.
- `DATABASE_PATH` points to a directory that `appuser` cannot write to (keep it inside `/app/data/`).

### `denied: permission_denied` or `unauthorized` when pulling from GHCR

- Verify your GitHub PAT has the `read:packages` scope and has not expired.
- Re-authenticate with `docker login ghcr.io -u <your-github-username> --password-stdin`.
- Ensure `IMAGE_NAME` in `.env` is completely **lowercase** (GHCR image names must be lowercase, e.g. `ghcr.io/username/repo-name:latest`).

### `permission denied while trying to connect to the Docker daemon socket`

Your user was added to the `docker` group, but the current SSH session has not picked up the change. Log out and reconnect over SSH, or run `newgrp docker`.

### `Bind for 0.0.0.0:8000 failed: port is already allocated`

Another process or container is already using port `8000`:

```bash
sudo ss -tulpn | grep 8000
docker ps -a
```

Either stop the conflicting process/container or change `HOST_PORT` in `.env`.

### Cannot reach `http://<EC2_PUBLIC_IP>:8000/health` from your browser

1. Confirm the container is healthy locally on EC2: `curl http://localhost:8000/health`.
2. Check the EC2 **Security Group** inbound rules to ensure TCP port `8000` is open.
3. If `ufw` is enabled on Ubuntu, allow the port (`sudo ufw status`).

### SQLite `unable to open database file`

If you bind-mounted a host directory instead of using the named Docker volume `task_data`, ensure the host directory is writable by UID `10001` (`appuser`), or switch back to the default named volume in `docker-compose.yml`.
