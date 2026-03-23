from pydantic import BaseModel

from app.enum import TaskState


class QueuedUserSync(BaseModel):
    task_id: str
    status: str = "queued"


class UserSyncStatus(BaseModel):
    task_id: str
    state: TaskState
    result: dict | None = None
    error: str | None = None
