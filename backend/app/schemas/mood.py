from datetime import datetime
from typing import Optional, List, Dict
from pydantic import BaseModel, Field


class MoodCreate(BaseModel):
    mood_score: int = Field(ge=1, le=5, description="1 (Very Low) to 5 (Great)")
    energy_level: int = Field(default=3, ge=1, le=5, description="1 (Drained) to 5 (Energized)")
    emotions: Optional[str] = Field(default=None, max_length=500)
    notes: Optional[str] = Field(default=None, max_length=2000)


class MoodOut(BaseModel):
    id: int
    user_id: int
    mood_score: int
    energy_level: int
    emotions: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class MoodStats(BaseModel):
    total_entries: int
    average_mood: float
    average_energy: float
    recent_trend: List[MoodOut] = []
    mood_distribution: Dict[int, int] = {}
