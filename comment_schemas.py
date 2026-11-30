from pydantic import BaseModel, ConfigDict, Field


class CommentCreate(BaseModel):
    text: str = Field(min_length=1)
    task_id: int = Field(gt=0)


class CommentUpdate(BaseModel):
    text: str = Field(min_length=1)


class CommentRead(BaseModel):
    id: int
    text: str
    task_id: int
    author_id: int

    model_config = ConfigDict(from_attributes=True)
