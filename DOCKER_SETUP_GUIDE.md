# MobiPrice AI Docker Setup

## Start

```powershell
$env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
docker compose up -d --build
docker compose ps
```

Open `http://localhost:8080`. The backend is at `http://localhost:8001`; host port 8000 is occupied by an existing Python process and was left untouched.

## Verify

```powershell
docker compose config
docker compose logs --tail=100
Invoke-RestMethod "http://localhost:8001/api/health"
```

## Restart and rebuild

```powershell
docker compose restart
docker compose up -d --build
docker compose down
docker compose build --no-cache
```

The `./data` bind mount persists SQLite data and reuses an existing `data\mobiprice.db`. Do not remove or replace this directory while containers are stopped.

## Windows prerequisite

Docker Desktop requires WSL 2, virtualization enabled in BIOS/UEFI, and Docker Engine running. The verified Docker CLI versions are Docker 29.10.2 and Docker Compose v5.8.1.
