from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Comment, Task, Project
from comment_schemas import CommentCreate, CommentUpdate


def create_comment(
    session: Session,
    data: CommentCreate,
    user_id: int
):
    task = session.scalar(
        select(Task)
        .join(Project)
        .where(
            Task.id == data.task_id,
            Project.owner_id == user_id
        )
    )

    if task is None:
        return None

    comment = Comment(
        text=data.text,
        task_id=data.task_id,
        author_id=user_id
    )

    session.add(comment)
    session.commit()
    session.refresh(comment)

    return comment


def get_comments(session: Session, user_id: int):
    return session.scalars(
        select(Comment)
        .join(Task)
        .join(Project)
        .where(Project.owner_id == user_id)
        .order_by(Comment.id)
    ).all()


def get_comment(
    session: Session,
    comment_id: int,
    user_id: int
):
    return session.scalar(
        select(Comment)
        .join(Task)
        .join(Project)
        .where(
            Comment.id == comment_id,
            Project.owner_id == user_id,
            Comment.author_id == user_id
        )
    )


def update_comment(
    session: Session,
    comment: Comment,
    data: CommentUpdate
):
    comment.text = data.text

    session.commit()
    session.refresh(comment)

    return comment


def delete_comment(session: Session, comment: Comment):
    session.delete(comment)
    session.commit()
