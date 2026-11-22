from typing import List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.session import get_db
from app.models.user import User
from app.models.checkin import DailyCheckIn
from app.schemas.checkin import CheckInCreate, CheckInOut
from app.api.v1.deps import get_current_active_user

router = APIRouter(prefix="/checkin", tags=["Daily Check-In"])


@router.post("/today", response_model=CheckInOut, status_code=status.HTTP_201_CREATED)
def log_today_checkin(
    checkin_in: CheckInCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    # Today's date filter
    now = datetime.now(timezone.utc)
    start_of_day = datetime(now.year, now.month, now.day, 0, 0, 0, tzinfo=timezone.utc)

    existing = (
        db.query(DailyCheckIn)
        .filter(
            DailyCheckIn.user_id == current_user.id,
            DailyCheckIn.created_at >= start_of_day,
        )
        .first()
    )

    if existing:
        existing.sleep_hours = checkin_in.sleep_hours
        existing.stress_level = checkin_in.stress_level
        existing.gratitude_note = checkin_in.gratitude_note
        existing.intention = checkin_in.intention
        db.commit()
        db.refresh(existing)
        return existing

    checkin = DailyCheckIn(
        user_id=current_user.id,
        sleep_hours=checkin_in.sleep_hours,
        stress_level=checkin_in.stress_level,
        gratitude_note=checkin_in.gratitude_note,
        intention=checkin_in.intention,
    )
    db.add(checkin)
    db.commit()
    db.refresh(checkin)
    return checkin


@router.get("/today", response_model=Optional[CheckInOut])
def get_today_checkin(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    start_of_day = datetime(now.year, now.month, now.day, 0, 0, 0, tzinfo=timezone.utc)

    return (
        db.query(DailyCheckIn)
        .filter(
            DailyCheckIn.user_id == current_user.id,
            DailyCheckIn.created_at >= start_of_day,
        )
        .first()
    )


@router.get("/history", response_model=List[CheckInOut])
def get_checkin_history(
    limit: int = 14,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(DailyCheckIn)
        .filter(DailyCheckIn.user_id == current_user.id)
        .order_by(DailyCheckIn.created_at.desc())
        .limit(limit)
        .all()
    )
