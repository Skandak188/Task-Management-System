from datetime import datetime
from pydantic import BaseModel, Field, AnyHttpUrl, field_validator

class PRIn(BaseModel):
    pr_url: AnyHttpUrl = Field(max_length=500)
