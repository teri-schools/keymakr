from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers.tasks import tasks_router as tasks_router
from services.task_service import TaskService


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.task_service = TaskService()
    yield


app = FastAPI(
    title="Task Manager API",
    description="API for managing tasks",
    version="0.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(tasks_router)
