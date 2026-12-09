from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class JournalCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    prompt_topic: Optional[str] = Field(default=None, max_length=255)
    mood_tag: Optional[str] = Field(default=None, max_length=50)


class JournalUpdate(BaseModel):
    title: Optional[str] = Field(default=None, max_length=255)
    content: Optional[str] = None
    mood_tag: Optional[str] = Field(default=None, max_length=50)


class JournalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    prompt_topic: Optional[str] = None
    title: str
    content: str
    mood_tag: Optional[str] = None
    created_at: datetime
    updated_at: datetime
