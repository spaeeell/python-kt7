from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


TaskStatus = Literal["todo", "in_progress", "done"]


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    project_id: int = Field(gt=0)


class TaskUpdate(BaseModel):
    title: str | None = Field(
        default=None, min_length=1, max_length=255
    )
    description: str | None = None
    status: TaskStatus | None = None


class TaskRead(BaseModel):
    id: int
    title: str
    description: str | None
    status: str
    project_id: int

    model_config = ConfigDict(from_attributes=True)
