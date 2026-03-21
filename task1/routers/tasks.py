from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import JSONResponse

from dependencies import get_task_service
from schemas.task import CreateTask, UpdateTask
from services.task_service import TaskService

tasks_router = APIRouter()


@tasks_router.get("/tasks")
def get_tasks(service: TaskService = Depends(get_task_service)):
    return service.get_all_tasks()


@tasks_router.post("/create_task")
def add_create_task(data: CreateTask, service: TaskService = Depends(get_task_service)):
    result = service.create_task(data)
    if result and type(result) is dict:
        return JSONResponse(content=result, status_code=201)
    else:
        raise HTTPException(status_code=400, detail="Failed to create task")

@tasks_router.put("/update_task/{task_id}")
def update_task_by_id(
    task_id: int, data: UpdateTask, service: TaskService = Depends(get_task_service)
):
    result = service.update_task(task_id, data)
    if result:
        return JSONResponse(content=result, status_code=200)
    else:
        raise HTTPException(status_code=404, detail="Task not found")

@tasks_router.delete("/delete_task/{task_id}")
def delete_task_by_id(task_id: int, service: TaskService = Depends(get_task_service)):
    result = service.delete_task(task_id)
    if result:
        return Response(status_code=204)
    else:
        raise HTTPException(status_code=404, detail="Task not found")