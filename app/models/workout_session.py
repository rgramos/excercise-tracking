from datetime import date
from sqlalchemy import Date, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class WorkoutSession(Base):
    __tablename__ = "workout_sessions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    duration_minutes: Mapped[int | None] = mapped_column()
    notes: Mapped[str | None] = mapped_column(Text)
    quality_score: Mapped[int | None] = mapped_column()

    exercise_sets: Mapped[list["ExerciseSet"]] = relationship(
        back_populates="workout_session", cascade="all, delete-orphan"
    )