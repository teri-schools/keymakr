from celery.result import AsyncResult

from app.tasks.celery_app import celery
from app.tasks.tasks import fetch_users_task
from app.schemas.sync import QueuedUserSync, UserSyncStatus


class UserSyncService:
    def queue_fetch_users(self) -> QueuedUserSync:
        async_result = fetch_users_task.delay()
        return QueuedUserSync(task_id=async_result.id)

    def get_sync_status(self, task_id: str) -> UserSyncStatus:
        result = AsyncResult(task_id, app=celery)
        state = result.state
        payload: dict | None = None
        err: str | None = None
        if result.successful():
            payload = result.result if isinstance(result.result, dict) else {"value": result.result}
        elif result.failed():
            err = str(result.result) if result.result else "Task failed"
        return UserSyncStatus(task_id=task_id, state=state, result=payload, error=err)
