from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database.session import Base


class SafetyEvent(Base):
    """
    Logs safety guardrail triggers (e.g., CRISIS, OUT_OF_SCOPE, OUTPUT_FALLBACK)
    for auditing and reliability metrics without storing sensitive personal message text.
    """

    __tablename__ = "safety_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True
    )
    session_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("chat_sessions.id", ondelete="SET NULL"), index=True, nullable=True
    )
    risk_level: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    action_taken: Mapped[str] = mapped_column(String(100), nullable=False)
    matched_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
