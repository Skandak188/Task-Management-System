
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


WorkItemType = Literal["epic", "feature", "story"]


class WorkItemCreate(BaseModel):
    type: WorkItemType
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None

    parent_id: int | None = None
    assigned_to: int | None = None

    priority: int | None = Field(default=None, ge=1, le=3)
    due_date: datetime | None = None
    sprint_id: int | None = None


class WorkItemUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None

    parent_id: int | None = None
    status: str | None = Field(default=None, min_length=1, max_length=30)

    assigned_to: int | None = None

    priority: int | None = Field(default=None, ge=1, le=3)
    due_date: datetime | None = None
    sprint_id: int | None = None


class WorkItemResponse(BaseModel):
    id: int
    type: WorkItemType
    title: str
    description: str | None

    parent_id: int | None
    status: str

    assigned_to: int | None

    priority: int | None
    due_date: datetime | None

    sprint_id: int | None
    completed_at: datetime | None

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
