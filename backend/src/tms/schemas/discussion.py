from datetime import datetime
from pydantic import BaseModel, Field, AnyHttpUrl, field_validator

class CommentIn(BaseModel):
    content: str = Field(min_length=1)
    parent_comment_id: int | None = None

class CommentPatch(BaseModel):
    content: str = Field(min_length=1)
