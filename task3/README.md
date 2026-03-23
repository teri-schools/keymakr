# Task 3: task priority ML (TensorFlow + FastAPI)

A small **text classification** demo: read employee tasks from a CSV (`task_description`, `priority`), train a **TensorFlow / Keras** model to predict **high** vs **low** priority, save the model, and expose **POST `/predict`** via **FastAPI**. Model accuracy is not the goal; this is a skills check for Python, ML libraries, and API wiring.

## Repository layout

| Path | Role |
|------|------|
| `data/tasks.csv` | Example training data |
| `scripts/train.py` | Load CSV, train classifier, write Keras SavedModel to `MODEL_DIR` |
| `app/main.py` | FastAPI app, loads model at startup when `MODEL_DIR` exists |
| `app/routers/predict.py` | `POST /predict` |
| `app/schemas/predict.py` | Request/response schemas |
| `docker-compose.yml`, `Dockerfile` | Single `api` service; model persisted on volume `/models` |

## Environment variables

| Variable | Purpose | Notes |
|----------|---------|--------|
| `MODEL_DIR` | Directory of the saved model | Default in code: `models/task_priority`. In Docker: `/models/task_priority` (see `.env.example`). |
| `TRAINING_DATA_PATH` | Default CSV path for `scripts/train.py` | Default: `data/tasks.csv`. In Docker: `/app/data/tasks.csv`. |

Copy `.env.example` to `.env` before Docker Compose (see comments in `.env.example` if you change paths).

## Run with Docker

From the `task3` directory:

```bash
cp .env.example .env
docker compose build
docker compose run --rm api python scripts/train.py
docker compose up
```

Training runs in the same image as the API. The image installs **`tensorflow-cpu`** from `requirements.txt` (swap to **`tensorflow`** in `requirements.txt` and rebuild if you need GPU).

Extra training options (paths, epochs, batch size, etc.):  
`docker compose run --rm api python scripts/train.py --help`

Training writes into the Compose volume mounted at `/models`, so the same model is available when the API container runs.

**HTTP API** (port 8000): OpenAPI at http://localhost:8000/docs. `GET /health`. `POST /predict` with body `{"task_description": "<text>"}` returns `{"priority": "high"|"low"}`. If no model exists at `MODEL_DIR`, the app still starts but **`/predict` returns 503** until you run training inside the stack.

### Smoke test

```bash
curl -s http://localhost:8000/health
curl -s -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"task_description":"Fix login bug on website"}'
```

## CSV format

Header and example rows:

```csv
task_description,priority
"Fix login bug on website",high
"Update documentation",low
```

`priority` must be `high` or `low` (case-insensitive after load).

## Stop Docker

```bash
docker compose down
```
