from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.dependencies import get_user_sync_service
from app.enum import TaskState
from app.schemas.sync import QueuedUserSync, UserSyncStatus
from app.services.user_sync_service import UserSyncService

sync_router = APIRouter()


@sync_router.post("/sync_users")
def sync_users(
    service: UserSyncService = Depends(get_user_sync_service),
) -> QueuedUserSync:
    return service.queue_fetch_users()


@sync_router.get("/sync_users_status/{task_id}")
def sync_users_status(
    task_id: str,
    service: UserSyncService = Depends(get_user_sync_service),
) -> UserSyncStatus:
    status = service.get_sync_status(task_id)
    if status.state in (TaskState.PENDING, TaskState.STARTED, TaskState.RETRY):
        code = 202
    elif status.state == TaskState.FAILURE:
        code = 500
    else:
        code = 200
    return JSONResponse(content=status.model_dump(), status_code=code)  # type: ignore
