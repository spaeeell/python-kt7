from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Project, Task
from task_schemas import TaskCreate, TaskUpdate


def create_task(
    session: Session,
    data: TaskCreate,
    owner_id: int
):
    project = session.scalar(
        select(Project).where(
            Project.id == data.project_id,
            Project.owner_id == owner_id
        )
    )

    if project is None:
        return None

    task = Task(
        title=data.title,
        description=data.description,
        project_id=data.project_id
    )

    session.add(task)
    session.commit()
    session.refresh(task)

    return task


def get_tasks(session: Session, owner_id: int):
    return session.scalars(
        select(Task)
        .join(Project)
        .where(Project.owner_id == owner_id)
        .order_by(Task.id)
    ).all()


def get_task(
    session: Session,
    task_id: int,
    owner_id: int
):
    return session.scalar(
        select(Task)
        .join(Project)
        .where(
            Task.id == task_id,
            Project.owner_id == owner_id
        )
    )


def update_task(
    session: Session,
    task: Task,
    data: TaskUpdate
):
    for key, value in data.model_dump(
        exclude_unset=True,
        exclude_none=True
    ).items():
        setattr(task, key, value)

    session.commit()
    session.refresh(task)

    return task


def delete_task(session: Session, task: Task):
    session.delete(task)
    session.commit()
