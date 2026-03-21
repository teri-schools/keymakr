from typing import Any

from schemas.task import CreateTask, UpdateTask, Task


class TaskService:
    def __init__(self) -> None:
        self._tasks: dict[int, dict[str, Any]] = {}

    def get_all_tasks(self) -> dict[int, Any]:
        return self._tasks

    def create_task(self, task_data: CreateTask) -> dict[str, Any]:
        task_id = len(self._tasks) + 1
        row = Task(
            title=task_data.title,
            description=task_data.description,
            state=task_data.state.value,
        ).model_dump()
        row["id"] = task_id
        self._tasks[task_id] = row
        return row

    def update_task(self, task_id: int, task_data: UpdateTask) -> dict[str, Any] | None:
        if task_id not in self._tasks:
            return None
        task = self._tasks[task_id]
        if task_data.title is not None:
            task["title"] = task_data.title
        if task_data.description is not None:
            task["description"] = task_data.description
        if task_data.state is not None:
            task["state"] = task_data.state.value
        return task

    def delete_task(self, task_id: int) -> dict[str, Any] | None:
        return self._tasks.pop(task_id, None)
