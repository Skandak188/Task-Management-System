from datetime import datetime
from pydantic import BaseModel, Field, AnyHttpUrl, field_validator

class TaskIn(BaseModel):
    story_id: int
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    assigned_to: int
    priority: int = Field(ge=1, le=3)
    estimated_hours: float = Field(gt=0)
    due_date: datetime | None = None
    parent_task_id: int | None = None

class TaskPatch(BaseModel):
    title: str | None = None
    description: str | None = None
    assigned_to: int | None = None
    progress: int | None = Field(default=None, ge=0, le=100)
    status: str | None = None
    priority: int | None = Field(default=None, ge=1, le=3)
    estimated_hours: float | None = Field(default=None, gt=0)
    actual_hours: float | None = Field(default=None, ge=0)
    due_date: datetime | None = None
