from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.db.models import TaskStatus
from app.schemas.comment import CommentRead


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    due_date: datetime | None = None
    assignee_id: int | None = Field(default=None, gt=0)


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    due_date: datetime | None = None
    assignee_id: int | None = Field(default=None, gt=0)


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    status: TaskStatus
    created_at: datetime
    updated_at: datetime
    due_date: datetime | None
    creator_id: int
    assignee_id: int | None
    comments: list[CommentRead] = Field(default_factory=list)
