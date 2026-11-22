from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.user import User
from app.models.journal import JournalEntry
from app.schemas.journal import JournalCreate, JournalUpdate, JournalOut
from app.api.v1.deps import get_current_active_user

router = APIRouter(prefix="/journal", tags=["Self-Reflection Journal"])

WELLNESS_PROMPTS = [
    {
        "category": "Gratitude & Joy",
        "prompts": [
            "What is one small, mundane thing that brought a spark of comfort or calm to your day?",
            "Name a person or memory that made you feel supported recently.",
            "What is something about your body or mind that you appreciate today?",
        ],
    },
    {
        "category": "Unpacking Stress",
        "prompts": [
            "What thought or responsibility felt heaviest today, and what is within your control right now?",
            "If your stress could speak in one gentle sentence, what need is it pointing to?",
            "What can you safely put down or postpone until tomorrow?",
        ],
    },
    {
        "category": "Self-Compassion",
        "prompts": [
            "What mistake or imperfection can you grant yourself forgiveness for today?",
            "How would you speak to your best friend if they were feeling the way you feel right now?",
            "Give yourself credit: What is one brave or resilient thing you did this week?",
        ],
    },
    {
        "category": "Emotional Awareness",
        "prompts": [
            "Where in your physical body are you holding tension, and what emotion might live there?",
            "Describe your current emotional weather in three vivid words.",
            "What boundary did you protect (or wish you had protected) today?",
        ],
    },
]


@router.get("/prompts")
def get_prompts():
    return WELLNESS_PROMPTS


@router.post("/entries", response_model=JournalOut, status_code=status.HTTP_201_CREATED)
def create_entry(
    entry_in: JournalCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    entry = JournalEntry(
        user_id=current_user.id,
        prompt_topic=entry_in.prompt_topic,
        title=entry_in.title,
        content=entry_in.content,
        mood_tag=entry_in.mood_tag,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("/entries", response_model=List[JournalOut])
def list_entries(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    entries = (
        db.query(JournalEntry)
        .filter(JournalEntry.user_id == current_user.id)
        .order_by(JournalEntry.created_at.desc())
        .all()
    )
    return entries


@router.get("/entries/{entry_id}", response_model=JournalOut)
def get_entry(
    entry_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    entry = (
        db.query(JournalEntry)
        .filter(JournalEntry.id == entry_id, JournalEntry.user_id == current_user.id)
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found.")
    return entry


@router.put("/entries/{entry_id}", response_model=JournalOut)
def update_entry(
    entry_id: int,
    entry_update: JournalUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    entry = (
        db.query(JournalEntry)
        .filter(JournalEntry.id == entry_id, JournalEntry.user_id == current_user.id)
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found.")

    if entry_update.title is not None:
        entry.title = entry_update.title
    if entry_update.content is not None:
        entry.content = entry_update.content
    if entry_update.mood_tag is not None:
        entry.mood_tag = entry_update.mood_tag

    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/entries/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(
    entry_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    entry = (
        db.query(JournalEntry)
        .filter(JournalEntry.id == entry_id, JournalEntry.user_id == current_user.id)
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found.")

    db.delete(entry)
    db.commit()
    return None
