from fastapi import Request

from app.services.user_sync_service import UserSyncService


def get_user_sync_service(request: Request) -> UserSyncService:
    return request.app.state.user_sync_service
