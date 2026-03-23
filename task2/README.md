# Task 2: user export (FastAPI + Celery + Redis)

The service fetches users from [JSONPlaceholder](https://jsonplaceholder.typicode.com/users) and writes `id`, `name`, and `email` to a CSV file. Work runs asynchronously via **Celery**; **Redis** is used as the message broker and result backend. A **FastAPI** HTTP API lets you trigger a sync manually and poll task status.

**Scheduled runs:** the **Celery Beat** container enqueues the same task on a timer; a **Celery worker** executes it. Interval: `FETCH_USERS_INTERVAL_SECONDS`.

## Repository layout

| Path | Role |
|------|------|
| `app/tasks/fetch_users.py` | HTTP call and CSV write |
| `app/tasks/tasks.py` | Celery task `fetch_users_task` |
| `app/tasks/celery_app.py` | Celery app and Beat schedule |
| `app/main.py` | FastAPI entrypoint |
| `app/routers/sync.py` | Sync HTTP routes |
| `app/services/user_sync_service.py` | Enqueue task and status by `task_id` |
| `app/schemas/sync.py`, `app/dependencies.py`, `app/enum.py` | API schemas and dependencies |
| `docker-compose.yml`, `Dockerfile` | Container build and orchestration |

## Environment variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `CELERY_BROKER_URL` | Redis broker URL | `.env.example`: `redis://redis:6379/0` (Compose service name). If unset, app default is `redis://localhost:6379/0`. |
| `CELERY_RESULT_BACKEND` | Task result storage | same as broker |
| `CSV_OUTPUT_PATH` | CSV file path | `/data/users.csv` |
| `USERS_API_URL` | Users list URL | `https://jsonplaceholder.typicode.com/users` |
| `FETCH_USERS_INTERVAL_SECONDS` | Beat interval (seconds) | `3600` |
| `CELERY_TIMEZONE` | Celery timezone | `UTC` |

## Run with Docker

From the `task2` directory, copy environment defaults (once per clone):

```bash
cp .env.example .env
```

Then:

```bash
docker compose up --build
```

**Services**

- API: http://localhost:8000 (Swagger: http://localhost:8000/docs)
- Redis: Celery broker on the Compose network at `redis:6379` (not published to the host in the default `docker-compose.yml`)
- CSV on shared volume `csv_data` at `/data/users.csv` inside containers

**Smoke test**

```bash
curl -s http://localhost:8000/health
curl -s -X POST http://localhost:8000/sync_users
# use task_id from the response:
curl -s http://localhost:8000/sync_users_status/<task_id>
```

**Inspect CSV** (after a successful run):

```bash
docker compose exec celery_worker head /data/users.csv
```

For shorter intervals while developing, set the same `FETCH_USERS_INTERVAL_SECONDS` (e.g. `120`) on both `celery_worker` and `celery_beat` in `docker-compose.yml`.

**Stop**

```bash
docker compose down
```
