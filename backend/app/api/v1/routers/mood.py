from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.session import get_db
from app.models.user import User
from app.models.mood import MoodEntry
from app.schemas.mood import MoodCreate, MoodOut, MoodStats
from app.api.v1.deps import get_current_active_user

router = APIRouter(prefix="/mood", tags=["Mood Tracking"])


@router.post("/entries", response_model=MoodOut, status_code=status.HTTP_201_CREATED)
def create_mood_entry(
    entry_in: MoodCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    entry = MoodEntry(
        user_id=current_user.id,
        mood_score=entry_in.mood_score,
        energy_level=entry_in.energy_level,
        emotions=entry_in.emotions,
        notes=entry_in.notes,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("/history", response_model=List[MoodOut])
def get_mood_history(
    limit: int = 30,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    entries = (
        db.query(MoodEntry)
        .filter(MoodEntry.user_id == current_user.id)
        .order_by(MoodEntry.created_at.desc())
        .limit(limit)
        .all()
    )
    return entries


@router.get("/stats", response_model=MoodStats)
def get_mood_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    entries = (
        db.query(MoodEntry)
        .filter(MoodEntry.user_id == current_user.id)
        .order_by(MoodEntry.created_at.asc())
        .all()
    )

    if not entries:
        return MoodStats(
            total_entries=0,
            average_mood=0.0,
            average_energy=0.0,
            recent_trend=[],
            mood_distribution={1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
        )

    total = len(entries)
    avg_mood = sum(e.mood_score for e in entries) / total
    avg_energy = sum(e.energy_level for e in entries) / total

    distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for e in entries:
        distribution[e.mood_score] = distribution.get(e.mood_score, 0) + 1

    return MoodStats(
        total_entries=total,
        average_mood=round(avg_mood, 2),
        average_energy=round(avg_energy, 2),
        recent_trend=entries[-14:],  # Last 14 entries for trend graphing
        mood_distribution=distribution,
    )
