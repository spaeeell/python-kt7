from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_session
from dependencies import get_current_user
from models import User
from project_schemas import ProjectCreate, ProjectUpdate, ProjectRead
from services import projects as project_service


router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("", response_model=ProjectRead, status_code=201)
def create_project(
    data: ProjectCreate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    return project_service.create_project(session, data, user.id)


@router.get("", response_model=list[ProjectRead])
def get_projects(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    return project_service.get_projects(session, user.id)


@router.get("/{project_id}", response_model=ProjectRead)
def get_project(
    project_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    project = project_service.get_project(
        session, project_id, user.id
    )

    if project is None:
        raise HTTPException(404, "Проект не найден")

    return project


@router.patch("/{project_id}", response_model=ProjectRead)
def update_project(
    project_id: int,
    data: ProjectUpdate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    project = project_service.get_project(
        session, project_id, user.id
    )

    if project is None:
        raise HTTPException(404, "Проект не найден")

    return project_service.update_project(session, project, data)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    project = project_service.get_project(
        session, project_id, user.id
    )

    if project is None:
        raise HTTPException(404, "Проект не найден")

    project_service.delete_project(session, project)
