from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Project
from project_schemas import ProjectCreate, ProjectUpdate


def create_project(
    session: Session,
    data: ProjectCreate,
    owner_id: int
):
    project = Project(
        **data.model_dump(),
        owner_id=owner_id
    )

    session.add(project)
    session.commit()
    session.refresh(project)

    return project


def get_projects(session: Session, owner_id: int):
    return session.scalars(
        select(Project).where(Project.owner_id == owner_id)
    ).all()


def get_project(
    session: Session,
    project_id: int,
    owner_id: int
):
    return session.scalar(
        select(Project).where(
            Project.id == project_id,
            Project.owner_id == owner_id
        )
    )


def update_project(
    session: Session,
    project: Project,
    data: ProjectUpdate
):
    for key, value in data.model_dump(
        exclude_unset=True
    ).items():
        setattr(project, key, value)

    session.commit()
    session.refresh(project)

    return project


def delete_project(session: Session, project: Project):
    session.delete(project)
    session.commit()
