
import enum

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    MODERATOR = "moderator"
    USER = "user"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        primary_key=True, autoincrement=True
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False
    )
    hashed_password: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    role: Mapped[str] = mapped_column(
        String(20), default=UserRole.USER
    )

    projects: Mapped[list["Project"]] = relationship(
        back_populates="owner"
    )
    comments: Mapped[list["Comment"]] = relationship(
        back_populates="author"
    )


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)

    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )

    owner: Mapped["User"] = relationship(
        back_populates="projects"
    )
    
    tasks: Mapped[list["Task"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan"
    )



class Task(Base):
    __tablename__ = "project_tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(
        String(20), default="todo"
    )

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id")
    )

    project: Mapped["Project"] = relationship(
        back_populates="tasks"
    )
    
    comments: Mapped[list["Comment"]] = relationship(
        back_populates="task",
        cascade="all, delete-orphan"
    )



class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str] = mapped_column(Text)

    task_id: Mapped[int] = mapped_column(
        ForeignKey("project_tasks.id")
    )
    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )

    task: Mapped["Task"] = relationship(
        back_populates="comments"
    )
    author: Mapped["User"] = relationship(
        back_populates="comments"
    )
