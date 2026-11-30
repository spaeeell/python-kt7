from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_session
from dependencies import get_current_user
from models import User
from comment_schemas import CommentCreate, CommentUpdate, CommentRead
from services import comments as comment_service


router = APIRouter(prefix="/comments", tags=["Comments"])


@router.post("", response_model=CommentRead, status_code=201)
def create_comment(
    data: CommentCreate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    comment = comment_service.create_comment(
        session, data, user.id
    )

    if comment is None:
        raise HTTPException(404, "Задача не найдена")

    return comment


@router.get("", response_model=list[CommentRead])
def get_comments(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    return comment_service.get_comments(session, user.id)


@router.get("/{comment_id}", response_model=CommentRead)
def get_comment(
    comment_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    comment = comment_service.get_comment(
        session, comment_id, user.id
    )

    if comment is None:
        raise HTTPException(404, "Комментарий не найден")

    return comment


@router.patch("/{comment_id}", response_model=CommentRead)
def update_comment(
    comment_id: int,
    data: CommentUpdate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    comment = comment_service.get_comment(
        session, comment_id, user.id
    )

    if comment is None:
        raise HTTPException(404, "Комментарий не найден")

    return comment_service.update_comment(
        session, comment, data
    )


@router.delete(
    "/{comment_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_comment(
    comment_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
):
    comment = comment_service.get_comment(
        session, comment_id, user.id
    )

    if comment is None:
        raise HTTPException(404, "Комментарий не найден")

    comment_service.delete_comment(session, comment)
