from datetime import datetime, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.models.chat import ChatSession
from app.models.checkin import DailyCheckIn
from app.models.journal import JournalEntry
from app.models.mood import MoodEntry
from app.models.user import User
from app.schemas.auth import UserProfileUpdate


def update_user_profile(db: Session, user: User, profile_in: UserProfileUpdate) -> User:
    if profile_in.full_name is not None:
        user.full_name = profile_in.full_name.strip()
    db.commit()
    db.refresh(user)
    return user


def delete_user_account(db: Session, user: User, current_password: str) -> None:
    if not verify_password(current_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )
    db.delete(user)
    db.commit()


def export_user_data(db: Session, user: User) -> dict:
    """Export all personal wellness data owned by the current user."""
    checkins = (
        db.query(DailyCheckIn)
        .filter(DailyCheckIn.user_id == user.id)
        .order_by(DailyCheckIn.created_at.desc())
        .all()
    )
    moods = (
        db.query(MoodEntry)
        .filter(MoodEntry.user_id == user.id)
        .order_by(MoodEntry.created_at.desc())
        .all()
    )
    journals = (
        db.query(JournalEntry)
        .filter(JournalEntry.user_id == user.id)
        .order_by(JournalEntry.created_at.desc())
        .all()
    )
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == user.id)
        .order_by(ChatSession.created_at.desc())
        .all()
    )

    return {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "platform": "MindHarbor (Non-Clinical Wellness Companion)",
        "profile": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "created_at": user.created_at.isoformat() if user.created_at else None,
        },
        "daily_checkins": [
            {
                "id": c.id,
                "mood_score": c.mood_score,
                "energy_level": c.energy_level,
                "sleep_quality": c.sleep_quality,
                "sleep_hours": c.sleep_hours,
                "stress_level": c.stress_level,
                "tags": c.tags,
                "gratitude_note": c.gratitude_note,
                "intention": c.intention,
                "notes": c.notes,
                "created_at": c.created_at.isoformat() if c.created_at else None,
            }
            for c in checkins
        ],
        "mood_entries": [
            {
                "id": m.id,
                "mood_score": m.mood_score,
                "energy_level": m.energy_level,
                "emotions": m.emotions,
                "notes": m.notes,
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in moods
        ],
        "journal_entries": [
            {
                "id": j.id,
                "title": j.title,
                "prompt_topic": j.prompt_topic,
                "content": j.content,
                "mood_tag": j.mood_tag,
                "created_at": j.created_at.isoformat() if j.created_at else None,
            }
            for j in journals
        ],
        "chat_sessions": [
            {
                "id": s.id,
                "title": s.title,
                "created_at": s.created_at.isoformat() if s.created_at else None,
                "messages": [
                    {
                        "role": msg.role,
                        "content": msg.content,
                        "risk_level": msg.risk_level,
                        "created_at": msg.created_at.isoformat() if msg.created_at else None,
                    }
                    for msg in s.messages
                ],
            }
            for s in sessions
        ],
    }
