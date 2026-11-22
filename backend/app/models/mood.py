from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.session import Base


class MoodEntry(Base):
    __tablename__ = "mood_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    mood_score: Mapped[int] = mapped_column(Integer, nullable=False)  # 1 to 5
    energy_level: Mapped[int] = mapped_column(Integer, nullable=False, default=3)  # 1 to 5
    emotions: Mapped[str] = mapped_column(String(500), nullable=True)  # Comma-separated emotion tags
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)

    user = relationship("User", back_populates="mood_entries")
