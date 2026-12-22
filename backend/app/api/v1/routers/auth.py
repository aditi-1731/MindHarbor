from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.user import User
from app.models.checkin import DailyCheckIn
from app.models.mood import MoodEntry
from app.models.journal import JournalEntry
from app.models.chat import ChatSession
from app.schemas.auth import (
    UserRegister,
    UserLogin,
    UserProfileUpdate,
    PasswordChangeRequest,
    AccountDeleteRequest,
    Token,
    UserOut,
)
from app.core.security import hash_password, verify_password, create_access_token
from app.api.v1.deps import get_current_active_user

router = APIRouter(prefix="/auth", tags=["Authentication & Profile"])


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(user_in: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user_in.email.lower()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists.",
        )

    hashed = hash_password(user_in.password)
    user = User(
        email=user_in.email.lower(),
        hashed_password=hashed,
        full_name=user_in.full_name.strip() if user_in.full_name else None,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id)
    return Token(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
    )


@router.post("/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email.lower()).first()
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Account is deactivated.")

    token = create_access_token(user.id)
    return Token(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
    )


@router.post("/refresh", response_model=Token)
def refresh_token(current_user: User = Depends(get_current_active_user)):
    """Issue a fresh JWT token for an authenticated active user."""
    token = create_access_token(current_user.id)
    return Token(
        access_token=token,
        token_type="bearer",
        user_id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
    )


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_active_user)):
    return current_user


@router.patch("/me", response_model=UserOut)
def update_profile(
    profile_in: UserProfileUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    if profile_in.full_name is not None:
        current_user.full_name = profile_in.full_name.strip()
    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/change-password", status_code=status.HTTP_200_OK)
def change_password(
    payload: PasswordChangeRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )
    current_user.hashed_password = hash_password(payload.new_password)
    db.commit()
    return {"status": "ok", "message": "Password updated successfully."}


@router.get("/export")
def export_my_data(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Export all personal wellness data owned by the current user."""
    checkins = (
        db.query(DailyCheckIn)
        .filter(DailyCheckIn.user_id == current_user.id)
        .order_by(DailyCheckIn.created_at.desc())
        .all()
    )
    moods = (
        db.query(MoodEntry)
        .filter(MoodEntry.user_id == current_user.id)
        .order_by(MoodEntry.created_at.desc())
        .all()
    )
    journals = (
        db.query(JournalEntry)
        .filter(JournalEntry.user_id == current_user.id)
        .order_by(JournalEntry.created_at.desc())
        .all()
    )
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.created_at.desc())
        .all()
    )

    return {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "platform": "MindHarbor (Non-Clinical Wellness Companion)",
        "profile": {
            "id": current_user.id,
            "email": current_user.email,
            "full_name": current_user.full_name,
            "created_at": current_user.created_at.isoformat() if current_user.created_at else None,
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


@router.delete("/account", status_code=status.HTTP_200_OK)
def delete_account(
    payload: AccountDeleteRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Verify password and permanently delete user account and all cascaded data."""
    if not verify_password(payload.password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password confirmation failed.",
        )
    db.delete(current_user)
    db.commit()
    return {"status": "ok", "message": "Account and all associated data permanently deleted."}
