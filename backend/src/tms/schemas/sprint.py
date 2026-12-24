from datetime import datetime
from pydantic import BaseModel, Field, AnyHttpUrl, field_validator

class SprintIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    goal: str | None = None
    epic_id: int
    start_date: datetime
    end_date: datetime
    status: str = Field(default='Planned', pattern='^(Planned|Active|Completed|Cancelled)$')

    @field_validator('start_date', 'end_date')
    @classmethod
    def require_timezone(cls, value):
        if value.tzinfo is None:
            raise ValueError('Sprint dates must include a timezone.')
        return value

class SprintPatch(BaseModel):
    name: str | None = None
    goal: str | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    status: str | None = None

    @field_validator('start_date', 'end_date')
    @classmethod
    def require_timezone(cls, value):
        if value is not None and value.tzinfo is None:
            raise ValueError('Sprint dates must include a timezone.')
        return value
