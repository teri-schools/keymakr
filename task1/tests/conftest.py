import pytest
from fastapi.testclient import TestClient

from dependencies import get_task_service
from main import app
from services.task_service import TaskService


@pytest.fixture
def task_service() -> TaskService: # in memory storage can't fixture
    return TaskService()


@pytest.fixture
def client(task_service: TaskService) -> TestClient:
    app.dependency_overrides[get_task_service] = lambda: task_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
