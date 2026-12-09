from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.session import Base


class DailyCheckIn(Base):
    __tablename__ = "daily_checkins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    mood_score: Mapped[int] = mapped_column(Integer, default=3)  # 1 to 5
    energy_level: Mapped[int] = mapped_column(Integer, default=3)  # 1 to 5
    sleep_quality: Mapped[int] = mapped_column(Integer, default=3)  # 1 to 5
    sleep_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    stress_level: Mapped[int] = mapped_column(Integer, default=3)  # 1 (Low) to 5 (Very High)
    tags: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # e.g. "study,family,friends,health"
    gratitude_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    intention: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)

    user = relationship("User", back_populates="checkins")
