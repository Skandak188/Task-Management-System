from datetime import datetime
from pydantic import BaseModel, Field, AnyHttpUrl, field_validator

class TagIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)

class TagAttach(BaseModel):
    tag_id: int
