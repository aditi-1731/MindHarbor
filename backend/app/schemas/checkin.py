from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class CheckInCreate(BaseModel):
    mood_score: int = Field(default=3, ge=1, le=5)
    energy_level: int = Field(default=3, ge=1, le=5)
    sleep_quality: int = Field(default=3, ge=1, le=5)
    sleep_hours: Optional[float] = Field(default=None, ge=0, le=24)
    stress_level: int = Field(default=3, ge=1, le=5)
    tags: Optional[str] = Field(default=None, max_length=255)
    gratitude_note: Optional[str] = Field(default=None, max_length=1000)
    intention: Optional[str] = Field(default=None, max_length=255)
    notes: Optional[str] = Field(default=None, max_length=1000)


class CheckInOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    mood_score: int
    energy_level: int
    sleep_quality: int
    sleep_hours: Optional[float] = None
    stress_level: int
    tags: Optional[str] = None
    gratitude_note: Optional[str] = None
    intention: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
