from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.sync import sync_router
from app.services.user_sync_service import UserSyncService


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.user_sync_service = UserSyncService()
    yield


app = FastAPI(
    title="Users sync API",
    description="Celery + Redis: вигрузка користувачів у CSV через зовнішнє API.",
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

app.include_router(sync_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
