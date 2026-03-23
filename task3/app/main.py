import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.predict import predict_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    path = os.environ.get("MODEL_DIR", "models/task_priority")
    app.state.priority_model = None
    if os.path.isdir(path):
        import app.priority_model  # noqa: F401 — register TaskPriorityClassifier for load
        from tensorflow import keras

        app.state.priority_model = keras.models.load_model(path, compile=False)
    yield


app = FastAPI(
    title="Task priority ML API",
    description="TensorFlow text classifier: high vs low priority.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(predict_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
