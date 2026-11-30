from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_session
from dependencies import get_current_user
from models import User
from task_schemas import TaskCreate, TaskUpdate, TaskRead
from services import project_tasks as task_service


router = APIRouter(
    prefix="/project-tasks",
    tags=["Project Tasks"]
)


@router.post("", response_model=TaskRead, status_code=201)
def create_task(
    data: TaskCreate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    task = task_service.create_task(session, data, user.id)

    if task is None:
        raise HTTPException(404, "Проект не найден")

    return task


@router.get("", response_model=list[TaskRead])
def get_tasks(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    return task_service.get_tasks(session, user.id)


@router.get("/{task_id}", response_model=TaskRead)
def get_task(
    task_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    task = task_service.get_task(session, task_id, user.id)

    if task is None:
        raise HTTPException(404, "Задача не найдена")

    return task


@router.patch("/{task_id}", response_model=TaskRead)
def update_task(
    task_id: int,
    data: TaskUpdate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    task = task_service.get_task(session, task_id, user.id)

    if task is None:
        raise HTTPException(404, "Задача не найдена")

    return task_service.update_task(session, task, data)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_task(
    task_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    task = task_service.get_task(session, task_id, user.id)

    if task is None:
        raise HTTPException(404, "Задача не найдена")

    task_service.delete_task(session, task)
