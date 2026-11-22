from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class CheckInCreate(BaseModel):
    sleep_hours: Optional[float] = Field(default=None, ge=0, le=24)
    stress_level: int = Field(default=3, ge=1, le=5)
    gratitude_note: Optional[str] = Field(default=None, max_length=1000)
    intention: Optional[str] = Field(default=None, max_length=255)


class CheckInOut(BaseModel):
    id: int
    user_id: int
    sleep_hours: Optional[float] = None
    stress_level: int
    gratitude_note: Optional[str] = None
    intention: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
